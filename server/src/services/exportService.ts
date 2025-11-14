import XLSX from 'xlsx';

import type { ProcessedPayload } from '../types.js';

function sheetFromRecords(records: Record<string, unknown>[]) {
  return XLSX.utils.json_to_sheet(records, { skipHeader: false });
}

export function buildExcelBuffer(processed: ProcessedPayload): Buffer {
  const workbook = XLSX.utils.book_new();

  XLSX.utils.book_append_sheet(
    workbook,
    sheetFromRecords(processed.rawInputs),
    'RawInputs',
  );

  XLSX.utils.book_append_sheet(
    workbook,
    sheetFromRecords(processed.normalization.rows.map((row) => ({ ...row }))),
    'NormalizedTransactions',
  );

  const aggregatesSheet = sheetFromRecords([
    {
      totalInvoices: processed.normalization.aggregates.totalInvoices,
      totalTaxableValue: processed.normalization.aggregates.totalTaxableValue,
      totalTax: processed.normalization.aggregates.totalTax,
      totalInvoiceValue: processed.normalization.aggregates.totalInvoiceValue,
    },
  ]);
  XLSX.utils.book_append_sheet(workbook, aggregatesSheet, 'Aggregates');

  const anomaliesSheet = sheetFromRecords(
    processed.normalization.anomalies.map((message, index) => ({
      id: index + 1,
      message,
    })),
  );
  XLSX.utils.book_append_sheet(workbook, anomaliesSheet, 'Anomalies');

  const finalPreviewSheet = sheetFromRecords([
    {
      gstin: processed.gstPayload.gstin,
      fp: processed.gstPayload.fp,
      version: processed.gstPayload.version,
      hash: processed.gstPayload.hash,
      b2csEntries: processed.gstPayload.b2cs.length,
      supecoEntries: processed.gstPayload.supeco.clttx.length,
      docIssueEntries: processed.gstPayload.doc_issue.doc_det.length,
    },
  ]);
  XLSX.utils.book_append_sheet(workbook, finalPreviewSheet, 'FinalITRPreview');

  return XLSX.write(workbook, { bookType: 'xlsx', type: 'buffer' }) as Buffer;
}






