import { calculateAggregates } from '../src/services/processors/baseProcessor';
import type { Platform, UploadedRow } from '../src/types';

function rowFactory(overrides: Partial<UploadedRow> = {}): UploadedRow {
  return {
    invoice_no: overrides.invoice_no ?? 'INV-1',
    invoice_date: overrides.invoice_date ?? '2025-06-10',
    transaction_type: overrides.transaction_type ?? 'Invoice',
    order_id: overrides.order_id ?? 'ORD-1',
    quantity: overrides.quantity ?? 1,
    item_description: overrides.item_description ?? 'Sample',
    hsn: overrides.hsn ?? '1234',
    sku: overrides.sku ?? 'SKU-1',
    tax_exclusive_gross: overrides.tax_exclusive_gross ?? 100,
    cgst_tax: overrides.cgst_tax ?? 9,
    sgst_tax: overrides.sgst_tax ?? 9,
    igst_tax: overrides.igst_tax ?? 0,
    utgst_tax: overrides.utgst_tax ?? 0,
    compensatory_cess: overrides.compensatory_cess ?? 0,
    total_tax_amount: overrides.total_tax_amount ?? 18,
    ship_to_state: overrides.ship_to_state ?? 'Karnataka',
    bill_from_state: overrides.bill_from_state ?? 'Karnataka',
    shipping_amount: overrides.shipping_amount ?? 5,
    promo_discounts: overrides.promo_discounts ?? 0,
    credit_note_no: overrides.credit_note_no ?? null,
    credit_note_date: overrides.credit_note_date ?? null,
    seller_gstin: overrides.seller_gstin ?? '27ABCDE1234F1Z5',
    taxable_value: overrides.taxable_value ?? 105,
    gst_type: overrides.gst_type ?? 'INTRA',
    invoice_value: overrides.invoice_value ?? 123,
    platform: overrides.platform ?? ('amazon' as Platform),
  };
}

describe('calculateAggregates', () => {
  it('aggregates totals and groups by POS and rate', () => {
    const aggregates = calculateAggregates([
      rowFactory({ invoice_no: 'INV-1' }),
      rowFactory({ invoice_no: 'INV-2', ship_to_state: 'Maharashtra' }),
    ]);

    expect(aggregates.totalInvoices).toBe(2);
    expect(aggregates.b2cs.length).toBeGreaterThanOrEqual(1);
    expect(aggregates.supeco[0].supgstin).toBe('27ABCDE1234F1Z5');
    expect(aggregates.docIssue[0].doc_typ).toBe('INV');
  });

  it('handles credit notes distinctly', () => {
    const aggregates = calculateAggregates([
      rowFactory({ transaction_type: 'Credit Note', credit_note_no: 'CR-1' }),
    ]);
    expect(aggregates.docIssue.find((entry) => entry.doc_typ === 'CRN')).toBeDefined();
  });
});

