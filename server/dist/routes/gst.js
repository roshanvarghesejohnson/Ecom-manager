import express from 'express';
import multer from 'multer';
import { buildExcelBuffer } from '../services/exportService.js';
import { processGstPlatforms } from '../services/gstProcessor.js';
import { getProcessedPayload, saveProcessedPayload } from '../services/resultStore.js';
import { logger } from '../utils/logger.js';
const upload = multer({ storage: multer.memoryStorage(), limits: { fileSize: 20 * 1024 * 1024 } });
const router = express.Router();
const SUPPORTED_PLATFORMS = ['amazon', 'flipkart', 'meesho'];
function isPlatform(candidate) {
    return typeof candidate === 'string' && SUPPORTED_PLATFORMS.includes(candidate);
}
function parsePlatformAssignments(body, files) {
    const assignments = [];
    const rawPlatform = body.platform ?? body.platforms ?? body.platformMap ?? body.platformAssignments;
    if (typeof rawPlatform === 'string') {
        try {
            const parsed = JSON.parse(rawPlatform);
            if (Array.isArray(parsed)) {
                parsed.forEach((value) => {
                    if (!isPlatform(value)) {
                        throw new Error(`Unsupported platform value in array: ${value}`);
                    }
                    assignments.push(value);
                });
            }
            else if (typeof parsed === 'object' && parsed !== null) {
                files.forEach((file) => {
                    const key = Object.keys(parsed).find((entry) => entry === file.originalname);
                    if (!key) {
                        throw new Error(`Missing platform mapping for file ${file.originalname}`);
                    }
                    const value = parsed[key];
                    if (!isPlatform(value)) {
                        throw new Error(`Unsupported platform value for file ${file.originalname}: ${value}`);
                    }
                    assignments.push(value);
                });
            }
            else if (isPlatform(parsed)) {
                assignments.push(...files.map(() => parsed));
            }
            else {
                throw new Error('Unsupported platform payload.');
            }
        }
        catch (error) {
            if (assignments.length === 0) {
                if (!isPlatform(rawPlatform)) {
                    throw new Error(`Invalid platform value: ${rawPlatform}. Expected one of ${SUPPORTED_PLATFORMS.join(', ')}`);
                }
                assignments.push(...files.map(() => rawPlatform));
            }
        }
    }
    else if (Array.isArray(rawPlatform)) {
        rawPlatform.forEach((value) => {
            if (!isPlatform(value)) {
                throw new Error(`Unsupported platform value in array: ${value}`);
            }
            assignments.push(value);
        });
    }
    else if (typeof rawPlatform === 'object' && rawPlatform !== null) {
        files.forEach((file) => {
            const value = rawPlatform[file.originalname];
            if (!isPlatform(value)) {
                throw new Error(`Unsupported platform value for file ${file.originalname}: ${value}`);
            }
            assignments.push(value);
        });
    }
    if (assignments.length === 0) {
        throw new Error('Platform metadata missing. Provide platform as a string, array, or JSON object matching uploaded files.');
    }
    if (assignments.length !== files.length) {
        throw new Error(`Platform assignments (${assignments.length}) do not match number of uploaded files (${files.length}).`);
    }
    const grouped = new Map();
    assignments.forEach((platform, index) => {
        const file = files[index];
        const current = grouped.get(platform) ?? [];
        current.push(file);
        grouped.set(platform, current);
    });
    return Array.from(grouped.entries()).map(([platform, groupedFiles]) => ({
        platform,
        files: groupedFiles,
    }));
}
router.post('/process', upload.array('files'), async (req, res, next) => {
    try {
        const files = req.files;
        if (!files || files.length === 0) {
            return res.status(400).json({ message: 'No files provided', errors: ['Upload at least one file'] });
        }
        const platformGroups = parsePlatformAssignments(req.body ?? {}, files);
        const processed = await processGstPlatforms(platformGroups);
        saveProcessedPayload(processed);
        logger.info({ fileId: processed.fileId, platforms: processed.platforms }, 'GST payload generated');
        return res.status(200).json({
            message: 'GST JSON generated successfully',
            fileId: processed.fileId,
            output: processed.gstPayload,
            sellerGstin: processed.normalization.sellerGstin,
            aggregates: processed.normalization.aggregates,
            anomalies: processed.normalization.anomalies,
            previewRows: processed.normalization.rows.slice(0, 50),
            platforms: processed.platforms,
        });
    }
    catch (error) {
        next(error);
    }
});
router.get('/export/json', (req, res) => {
    const fileId = req.query.fileId;
    if (!fileId) {
        return res.status(400).json({ message: 'fileId query parameter is required' });
    }
    const processed = getProcessedPayload(fileId);
    if (!processed) {
        return res.status(404).json({ message: `No payload found for fileId ${fileId}` });
    }
    return res.status(200).json(processed.gstPayload);
});
router.get('/export/xlsx', (req, res) => {
    const fileId = req.query.fileId;
    if (!fileId) {
        return res.status(400).json({ message: 'fileId query parameter is required' });
    }
    const processed = getProcessedPayload(fileId);
    if (!processed) {
        return res.status(404).json({ message: `No payload found for fileId ${fileId}` });
    }
    const buffer = buildExcelBuffer(processed);
    res.setHeader('Content-Disposition', `attachment; filename=gstflow-${fileId}.xlsx`);
    res.setHeader('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
    return res.status(200).send(buffer);
});
export default router;
//# sourceMappingURL=gst.js.map