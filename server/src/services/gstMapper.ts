import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

import type {
  GstPayload,
  NormalizationResult,
  Platform,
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

function resolveSupplierGstin(platform: Platform, fallback: string): string {
  const config = supplierConfig[platform];
  if (!config) {
    return fallback || '00AAAAA0000A1Z5';
  }
  const values = Object.values(config);
  if (values.includes(fallback)) {
    return fallback;
  }
  return values[0] ?? fallback ?? '00AAAAA0000A1Z5';
}

export function buildGstPayload(
  platform: Platform,
  normalization: NormalizationResult,
): GstPayload {
  const filingPeriod = deriveFilingPeriod(normalization.rows);
  const gstin =
    normalization.sellerGstin ||
    resolveSupplierGstin(platform, normalization.rows[0]?.seller_gstin ?? '');

  const payload: GstPayload = {
    gstin,
    fp: filingPeriod,
    version: 'GSTFLOW-AUTOMATOR-1.0.0',
    hash: '',
    b2cs: normalization.aggregates.b2cs,
    supeco: {
      clttx: normalization.aggregates.supeco.map((entry) => ({
        ...entry,
        supgstin: resolveSupplierGstin(platform, entry.supgstin),
      })),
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
  platform: Platform,
  normalization: NormalizationResult,
  rawInputs: Record<string, unknown>[],
): ProcessedPayload {
  const fileId = crypto
    .createHash('sha1')
    .update(JSON.stringify(rawInputs).slice(0, 4096))
    .digest('hex');
  const gstPayload = buildGstPayload(platform, normalization);
  const processed: ProcessedPayload = {
    fileId,
    gstPayload,
    normalization,
    rawInputs,
    createdAt: new Date().toISOString(),
    platform,
  };
  return processed;
}

