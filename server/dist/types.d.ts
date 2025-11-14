export type Platform = 'amazon' | 'flipkart' | 'meesho';
export interface UploadedRow {
    invoice_no: string;
    invoice_date: string;
    transaction_type: string;
    order_id: string;
    quantity: number;
    item_description: string;
    hsn: string;
    sku: string;
    tax_exclusive_gross: number;
    cgst_tax: number;
    sgst_tax: number;
    igst_tax: number;
    utgst_tax: number;
    compensatory_cess: number;
    total_tax_amount: number;
    ship_to_state: string;
    bill_from_state: string;
    shipping_amount: number;
    promo_discounts: number;
    credit_note_no: string | null;
    credit_note_date: string | null;
    seller_gstin: string;
    taxable_value: number;
    gst_type: 'INTRA' | 'INTER';
    invoice_value: number;
    platform: Platform;
}
export interface ParsingContext {
    platform: Platform;
    requestId: string;
}
export interface NormalizationResult {
    rows: UploadedRow[];
    sellerGstin: string;
    anomalies: string[];
    aggregates: Aggregates;
}
export interface Aggregates {
    totalInvoices: number;
    totalTaxableValue: number;
    totalTax: number;
    totalInvoiceValue: number;
    b2cs: B2csEntry[];
    supeco: SupecoEntry[];
    docIssue: DocIssueSummary[];
}
export interface B2csEntry {
    pos: string;
    rt: number;
    txval: number;
    iamt: number;
    camt: number;
    samt: number;
    csamt: number;
}
export interface SupecoEntry {
    supgstin: string;
    suppval: number;
    taxval: number;
    igst: number;
    cgst: number;
    sgst: number;
    cess: number;
}
export interface DocIssueSummary {
    doc_typ: 'INV' | 'CRN' | 'DBN';
    from: string;
    to: string;
    totnum: number;
    cancel: number;
    net_issue: number;
}
export interface GstPayload {
    gstin: string;
    fp: string;
    version: string;
    hash: string;
    b2cs: B2csEntry[];
    supeco: {
        clttx: SupecoEntry[];
    };
    doc_issue: {
        doc_det: DocIssueSummary[];
    };
}
export interface ProcessedPayload {
    fileId: string;
    gstPayload: GstPayload;
    normalization: NormalizationResult;
    rawInputs: Record<string, unknown>[];
    createdAt: string;
    platforms: Platform[];
}
export interface PlatformProcessResult {
    platform: Platform;
    normalization: NormalizationResult;
    rawRows: Record<string, unknown>[];
}
//# sourceMappingURL=types.d.ts.map