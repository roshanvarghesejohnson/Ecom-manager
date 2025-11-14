import fs from 'node:fs';
import path from 'node:path';
import { Readable } from 'node:stream';

import { parse as csvParse } from '@fast-csv/parse';
import XLSX from 'xlsx';

import type {
  Aggregates,
  B2csEntry,
  DocIssueSummary,
  NormalizationResult,
  Platform,
  PlatformProcessResult,
  SupecoEntry,
  UploadedRow,
} from '../../types.js';
import { logger } from '../../utils/logger.js';

type RawRow = Record<string, unknown>;

interface ColumnMapping {
  [canonicalField: string]: string[];
}

function resolveDataPath(...segments: string[]): string {
  const candidates = [
    path.resolve(process.cwd(), ...segments),
    path.resolve(process.cwd(), 'src', ...segments),
    path.resolve(process.cwd(), 'dist', ...segments),
  ];
  for (const candidate of candidates) {
    if (fs.existsSync(candidate)) {
      return candidate;
    }
  }
  throw new Error(`Could not resolve data path for ${segments.join('/')}`);
}

const posCodesPath = resolveDataPath('config', 'pos_codes.json');
const posCodes = JSON.parse(fs.readFileSync(posCodesPath, 'utf-8')) as Record<string, string>;
const columnMappingsDir = resolveDataPath('column_mappings');

function normalizeHeader(value: string): string {
  return value.replace(/\s+/g, '').replace(/[^a-zA-Z0-9]/g, '').toLowerCase();
}

function loadColumnMapping(platform: Platform): ColumnMapping {
  const mappingPath = path.join(columnMappingsDir, `${platform}.json`);
  if (!fs.existsSync(mappingPath)) {
    throw new Error(`Column mapping not found for platform: ${platform}`);
  }
  const mappingContent = fs.readFileSync(mappingPath, 'utf-8');
  const mapping = JSON.parse(mappingContent) as ColumnMapping;
  return Object.fromEntries(
    Object.entries(mapping).map(([key, values]) => [
      key,
      Array.from(
        new Set(
          [key, ...(Array.isArray(values) ? values : [])].map((value) => normalizeHeader(value)),
        ),
      ),
    ]),
  );
}

function toNumber(value: unknown, fallback = 0): number {
  if (typeof value === 'number') {
    return value;
  }
  if (typeof value === 'string') {
    const cleaned = value.replace(/[,]/g, '').trim();
    if (cleaned === '') {
      return fallback;
    }
    const parsed = Number.parseFloat(cleaned);
    return Number.isFinite(parsed) ? parsed : fallback;
  }
  return fallback;
}

function toString(value: unknown): string {
  if (value == null) {
    return '';
  }
  return String(value).trim();
}

async function parseCsv(buffer: Buffer): Promise<RawRow[]> {
  return new Promise((resolve, reject) => {
    const rows: RawRow[] = [];
    const stream = Readable.from(buffer.toString('utf-8'));
    stream
      .pipe(
        csvParse({
          headers: true,
          ignoreEmpty: true,
          trim: true,
        }),
      )
      .on('error', (error) => reject(error))
      .on('data', (row) => rows.push(row))
      .on('end', () => resolve(rows));
  });
}

async function parseSpreadsheet(buffer: Buffer): Promise<RawRow[]> {
  const workbook = XLSX.read(buffer, { type: 'buffer' });
  const rows: RawRow[] = [];

  workbook.SheetNames.forEach((sheetName) => {
    const worksheet = workbook.Sheets[sheetName];
    const sheetJson = XLSX.utils.sheet_to_json<Record<string, unknown>>(worksheet, {
      defval: '',
    });
    rows.push(...sheetJson);
  });

  return rows;
}

async function parseFile(file: Express.Multer.File): Promise<RawRow[]> {
  const extension = path.extname(file.originalname).toLowerCase();

  if (extension === '.csv' || file.mimetype === 'text/csv') {
    return parseCsv(file.buffer);
  }

  if (['.xls', '.xlsx'].includes(extension)) {
    return parseSpreadsheet(file.buffer);
  }

  throw new Error(`Unsupported file type: ${file.originalname}`);
}

function resolveStateCode(state: string): string {
  const trimmed = state.trim();
  if (trimmed === '') {
    return '00';
  }
  if (/^\d{2}$/.test(trimmed)) {
    return trimmed;
  }
  const normalized = trimmed.toLowerCase();
  const entry = Object.entries(posCodes).find(
    ([name]) => name.toLowerCase() === normalized || normalized.includes(name.toLowerCase()),
  );
  return entry ? entry[1] : '00';
}

function determineDocumentType(row: UploadedRow): DocIssueSummary['doc_typ'] {
  const txType = row.transaction_type.toLowerCase();
  if (txType.includes('credit')) {
    return 'CRN';
  }
  if (txType.includes('debit')) {
    return 'DBN';
  }
  return 'INV';
}

function round2(value: number): number {
  return Number(Number(value).toFixed(2));
}

function mapRow(row: RawRow, mapping: ColumnMapping): Record<string, unknown> {
  const normalizedSource = Object.fromEntries(
    Object.entries(row).map(([key, value]) => [normalizeHeader(key), value]),
  );

  const mapped: Record<string, unknown> = {};
  for (const [canonicalField, candidates] of Object.entries(mapping)) {
    for (const candidate of candidates) {
      if (candidate in normalizedSource) {
        mapped[canonicalField] = normalizedSource[candidate];
        break;
      }
    }
  }
  return mapped;
}

function computeTaxableValues(platform: Platform, row: Record<string, unknown>): UploadedRow {
  const taxExclusiveGross = toNumber(row.tax_exclusive_gross);
  const cgst = toNumber(row.cgst_tax);
  const sgst = toNumber(row.sgst_tax);
  const igst = toNumber(row.igst_tax);
  const utgst = toNumber(row.utgst_tax);
  const cess = toNumber(row.compensatory_cess);
  const shipping = toNumber(row.shipping_amount);
  const discount = toNumber(row.promo_discounts);
  const quantity = toNumber(row.quantity, 0);

  let totalTax = cgst + sgst + igst + utgst + cess;
  const suppliedTotalTaxAmount = toNumber(row.total_tax_amount, totalTax);
  if (totalTax === 0 && suppliedTotalTaxAmount > 0) {
    totalTax = suppliedTotalTaxAmount;
  }

  const taxableValue = Number((taxExclusiveGross - discount + shipping).toFixed(2));
  const invoiceValue = Number((taxableValue + totalTax).toFixed(2));

  const billFrom = toString(row.bill_from_state);
  const shipTo = toString(row.ship_to_state);
  const gstType = resolveStateCode(billFrom) === resolveStateCode(shipTo) ? 'INTRA' : 'INTER';

  return {
    invoice_no: toString(row.invoice_no),
    invoice_date: toString(row.invoice_date),
    transaction_type: toString(row.transaction_type) || 'Invoice',
    order_id: toString(row.order_id),
    quantity,
    item_description: toString(row.item_description),
    hsn: toString(row.hsn),
    sku: toString(row.sku),
    tax_exclusive_gross: Number(taxExclusiveGross.toFixed(2)),
    cgst_tax: Number(cgst.toFixed(2)),
    sgst_tax: Number(sgst.toFixed(2)),
    igst_tax: Number(igst.toFixed(2)),
    utgst_tax: Number(utgst.toFixed(2)),
    compensatory_cess: Number(cess.toFixed(2)),
    total_tax_amount: Number(totalTax.toFixed(2)),
    ship_to_state: shipTo,
    bill_from_state: billFrom,
    shipping_amount: Number(shipping.toFixed(2)),
    promo_discounts: Number(discount.toFixed(2)),
    credit_note_no: toString(row.credit_note_no) || null,
    credit_note_date: toString(row.credit_note_date) || null,
    seller_gstin: toString(row.seller_gstin),
    taxable_value: taxableValue,
    gst_type: gstType,
    invoice_value: invoiceValue,
    platform,
  };
}

export function calculateAggregates(rows: UploadedRow[]): Aggregates {
  const b2csMap = new Map<string, B2csEntry>();
  const supecoMap = new Map<string, SupecoEntry>();
  const docMap = new Map<string, DocIssueSummary>();

  let totalTaxable = 0;
  let totalTax = 0;
  let totalInvoice = 0;

  rows.forEach((row) => {
    totalTaxable += row.taxable_value;
    totalTax += row.total_tax_amount;
    totalInvoice += row.invoice_value;

    const pos = resolveStateCode(row.ship_to_state);
    const rate = row.taxable_value === 0 ? 0 : round2((row.total_tax_amount / row.taxable_value) * 100);
    const key = `${pos}-${rate}`;
    const existingB2cs = b2csMap.get(key) ?? {
      pos,
      rt: rate,
      txval: 0,
      iamt: 0,
      camt: 0,
      samt: 0,
      csamt: 0,
    };
    existingB2cs.txval = round2(existingB2cs.txval + row.taxable_value);
    existingB2cs.iamt = round2(existingB2cs.iamt + row.igst_tax);
    existingB2cs.camt = round2(existingB2cs.camt + row.cgst_tax);
    existingB2cs.samt = round2(existingB2cs.samt + row.sgst_tax);
    existingB2cs.csamt = round2(existingB2cs.csamt + row.compensatory_cess);
    b2csMap.set(key, existingB2cs);

    const supplierKey = row.seller_gstin || 'UNKNOWN';
    const existingSupeco = supecoMap.get(supplierKey) ?? {
      supgstin: supplierKey,
      suppval: 0,
      taxval: 0,
      igst: 0,
      cgst: 0,
      sgst: 0,
      cess: 0,
    };
    existingSupeco.suppval = round2(existingSupeco.suppval + row.invoice_value);
    existingSupeco.taxval = round2(existingSupeco.taxval + row.taxable_value);
    existingSupeco.igst = round2(existingSupeco.igst + row.igst_tax);
    existingSupeco.cgst = round2(existingSupeco.cgst + row.cgst_tax);
    existingSupeco.sgst = round2(existingSupeco.sgst + row.sgst_tax);
    existingSupeco.cess = round2(existingSupeco.cess + row.compensatory_cess);
    supecoMap.set(supplierKey, existingSupeco);

    const docType = determineDocumentType(row);
    const identifier = docType === 'CRN' && row.credit_note_no ? row.credit_note_no : row.invoice_no;

    if (identifier) {
      const existingDoc = docMap.get(docType) ?? {
        doc_typ: docType,
        from: identifier,
        to: identifier,
        totnum: 0,
        cancel: 0,
        net_issue: 0,
      };
      existingDoc.totnum += 1;
      existingDoc.net_issue += 1;
      if (existingDoc.from > identifier) {
        existingDoc.from = identifier;
      }
      if (existingDoc.to < identifier) {
        existingDoc.to = identifier;
      }
      docMap.set(docType, existingDoc);
    }
  });

  return {
    totalInvoices: rows.length,
    totalTaxableValue: round2(totalTaxable),
    totalTax: round2(totalTax),
    totalInvoiceValue: round2(totalInvoice),
    b2cs: Array.from(b2csMap.values()),
    supeco: Array.from(supecoMap.values()),
    docIssue: Array.from(docMap.values()),
  };
}

export async function processWithMapping(
  platform: Platform,
  files: Express.Multer.File[],
): Promise<PlatformProcessResult> {
  const mapping = loadColumnMapping(platform);
  const rawRows: RawRow[] = [];
  const normalizedRows: UploadedRow[] = [];
  const anomalies: string[] = [];

  for (const file of files) {
    const parsedRows = await parseFile(file);
    rawRows.push(
      ...parsedRows.map((row) => ({
        source_file: file.originalname,
        ...row,
      })),
    );
    parsedRows.forEach((row, index) => {
      const mappedRow = mapRow(row, mapping);
      try {
        const normalized = computeTaxableValues(platform, mappedRow);
        normalizedRows.push(normalized);
      } catch (error) {
        const err = error as Error;
        anomalies.push(
          `Row ${index + 1} in file ${file.originalname} could not be normalized: ${err.message}`,
        );
      }
    });
  }

  const sellerGstin =
    normalizedRows.map((row) => row.seller_gstin).find((value) => value && value.length > 0) ?? '';

  if (!sellerGstin) {
    anomalies.push('Seller GSTIN could not be determined from the uploaded files.');
  }

  const aggregates = calculateAggregates(normalizedRows);

  logger.debug(
    { normalizedCount: normalizedRows.length, platform },
    'Parsed and normalized platform rows',
  );

  const normalization: NormalizationResult = {
    rows: normalizedRows,
    sellerGstin,
    anomalies,
    aggregates,
  };

  return {
    platform,
    normalization,
    rawRows,
  };
}

