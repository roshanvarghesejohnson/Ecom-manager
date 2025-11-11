import express from 'express';
import multer from 'multer';
import { buildExcelBuffer } from '../services/exportService.js';
import { buildProcessedPayload } from '../services/gstMapper.js';
import { parseAndNormalize } from '../services/parserService.js';
import { getProcessedPayload, saveProcessedPayload } from '../services/resultStore.js';
import { logger } from '../utils/logger.js';
const upload = multer({ storage: multer.memoryStorage(), limits: { fileSize: 20 * 1024 * 1024 } });
const router = express.Router();
router.post('/process', upload.array('files'), async (req, res, next) => {
    try {
        const platform = (req.body.platform || '').toLowerCase();
        if (!['amazon', 'flipkart', 'meesho'].includes(platform)) {
            return res.status(400).json({ message: 'Unsupported platform', errors: ['Invalid platform'] });
        }
        const files = req.files;
        if (!files || files.length === 0) {
            return res.status(400).json({ message: 'No files provided', errors: ['Upload at least one file'] });
        }
        const { normalization, rawRows } = await parseAndNormalize(files, platform);
        const processed = buildProcessedPayload(platform, normalization, rawRows);
        saveProcessedPayload(processed);
        logger.info({ fileId: processed.fileId, platform }, 'GST payload generated');
        return res.status(200).json({
            message: 'GST JSON generated successfully',
            fileId: processed.fileId,
            output: processed.gstPayload,
            sellerGstin: processed.normalization.sellerGstin,
            aggregates: processed.normalization.aggregates,
            anomalies: processed.normalization.anomalies,
            previewRows: processed.normalization.rows.slice(0, 50),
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