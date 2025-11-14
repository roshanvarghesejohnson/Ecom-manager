import { buildGstPayload } from '../src/services/gstMapper';
import { calculateAggregates } from '../src/services/processors/baseProcessor';
import type { NormalizationResult, Platform, PlatformProcessResult, UploadedRow } from '../src/types';

const baseRow: UploadedRow = {
  invoice_no: 'INV-1',
  invoice_date: '2025-07-15',
  transaction_type: 'Invoice',
  order_id: 'ORD-1',
  quantity: 1,
  item_description: 'Sample',
  hsn: '1234',
  sku: 'SKU-1',
  tax_exclusive_gross: 1000,
  cgst_tax: 90,
  sgst_tax: 90,
  igst_tax: 0,
  utgst_tax: 0,
  compensatory_cess: 0,
  total_tax_amount: 180,
  ship_to_state: 'Karnataka',
  bill_from_state: 'Karnataka',
  shipping_amount: 50,
  promo_discounts: 10,
  credit_note_no: null,
  credit_note_date: null,
  seller_gstin: '27ABCDE1234F1Z5',
  taxable_value: 1040,
  gst_type: 'INTRA',
  invoice_value: 1220,
  platform: 'amazon',
};

function buildNormalization(rows: UploadedRow[]): NormalizationResult {
  return {
    rows,
    sellerGstin: rows[0]?.seller_gstin ?? '',
    anomalies: [],
    aggregates: calculateAggregates(rows),
  };
}

describe('buildGstPayload', () => {
  it('creates a valid payload with hash and filing period', () => {
    const normalization = buildNormalization([baseRow]);
    const platformResults: PlatformProcessResult[] = [
      {
        platform: 'amazon',
        normalization,
        rawRows: [],
      },
    ];
    const payload = buildGstPayload(platformResults, normalization);

    expect(payload.gstin).toBe('27ABCDE1234F1Z5');
    expect(payload.fp).toBe('2025-07');
    expect(payload.version).toBe('GSTFLOW-AUTOMATOR-1.0.0');
    expect(payload.hash).toHaveLength(64);
    expect(payload.b2cs).toHaveLength(1);
    expect(payload.supeco.clttx[0]).toMatchObject({
      supgstin: '27ABCDE1234F1Z5',
      suppval: expect.any(Number),
    });
  });

  it('falls back to supplier config when GSTIN missing', () => {
    const row = { ...baseRow, seller_gstin: '', platform: 'flipkart' as Platform };
    const normalization = buildNormalization([row]);
    const platformResults: PlatformProcessResult[] = [
      {
        platform: 'flipkart',
        normalization,
        rawRows: [],
      },
    ];
    const payload = buildGstPayload(platformResults, normalization);
    expect(payload.gstin).toBeDefined();
    expect(payload.gstin).toMatch(/^[0-9A-Z]{15}$/);
  });
});

