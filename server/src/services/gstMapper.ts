import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

import type {
  GstPayload,
  NormalizationResult,
  Platform,
  PlatformProcessResult,
  ProcessedPayload,
  UploadedRow,
} from '../types.js';
import { validateGstPayload } from '../utils/validation.js';

function loadSupplierConfig(): Record<string, Record<string, string>> {
  const candidates = [
    path.resolve(process.cwd(), 'config', 'supplierGstins.json'),
    path.resolve(process.cwd(), 'src', 'config', 'supplierGstins.json'),
    path.resolve(process.cwd(), 'dist', 'config', 'supplierGstins.json'),
  ];
  for (const candidate of candidates) {
    if (fs.existsSync(candidate)) {
      const content = fs.readFileSync(candidate, 'utf-8');
      return JSON.parse(content) as Record<string, Record<string, string>>;
    }
  }
  throw new Error('supplierGstins.json not found');
}

const supplierConfig = loadSupplierConfig();

function deriveFilingPeriod(rows: UploadedRow[]): string {
  const dates = rows
    .map((row) => new Date(row.invoice_date))
    .filter((date) => !Number.isNaN(date.getTime()));
  if (dates.length === 0) {
    const now = new Date();
    return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`;
  }
  const mostRecent = dates.sort((a, b) => b.getTime() - a.getTime())[0];
  return `${mostRecent.getFullYear()}-${String(mostRecent.getMonth() + 1).padStart(2, '0')}`;
}

export function buildGstPayload(
  platformResults: PlatformProcessResult[],
  normalization: NormalizationResult,
): GstPayload {
  const filingPeriod = deriveFilingPeriod(normalization.rows);
  const defaultPlatform = platformResults[0]?.platform ?? 'amazon';
  const supplierLookup = new Map<string, Platform>();

  platformResults.forEach((result) => {
    if (result.normalization.sellerGstin) {
      supplierLookup.set(result.normalization.sellerGstin, result.platform);
    }
    result.normalization.rows.forEach((row) => {
      if (row.seller_gstin && !supplierLookup.has(row.seller_gstin)) {
        supplierLookup.set(row.seller_gstin, row.platform);
      }
    });
  });

  const gstin =
    normalization.sellerGstin ||
    platformResults
      .map((result) => result.normalization.sellerGstin)
      .find((candidate) => candidate) ||
    supplierConfig[defaultPlatform]?.default ||
    normalization.rows[0]?.seller_gstin ||
    '00AAAAA0000A1Z5';

  const payload: GstPayload = {
    gstin,
    fp: filingPeriod,
    version: 'GSTFLOW-AUTOMATOR-1.0.0',
    hash: '',
    b2cs: normalization.aggregates.b2cs,
    supeco: {
      clttx: normalization.aggregates.supeco.map((entry) => {
        const owningPlatform = supplierLookup.get(entry.supgstin) ?? defaultPlatform;
        const platformConfig = supplierConfig[owningPlatform] ?? {};
        const defaultSupplier = Object.values(platformConfig).find((value) => value) ?? entry.supgstin;
        return {
          ...entry,
          supgstin: defaultSupplier,
        };
      }),
    },
    doc_issue: {
      doc_det: normalization.aggregates.docIssue,
    },
  };

  const hash = crypto
    .createHash('sha256')
    .update(JSON.stringify({ ...payload, hash: undefined }))
    .digest('hex');
  payload.hash = hash;

  validateGstPayload(payload);

  return payload;
}

export function buildProcessedPayload(
  platformResults: PlatformProcessResult[],
  normalization: NormalizationResult,
  rawInputs: Record<string, unknown>[],
): ProcessedPayload {
  const fileId = crypto
    .createHash('sha1')
    .update(JSON.stringify(rawInputs).slice(0, 4096))
    .digest('hex');
  const gstPayload = buildGstPayload(platformResults, normalization);
  const processed: ProcessedPayload = {
    fileId,
    gstPayload,
    normalization,
    rawInputs,
    createdAt: new Date().toISOString(),
    platforms: platformResults.map((result) => result.platform),
  };
  return processed;
}

