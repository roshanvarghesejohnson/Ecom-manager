"""Amazon mapping helpers."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Tuple

logger = logging.getLogger(__name__)

ESSENTIAL_FIELDS = [
    "Invoice Number",
    "Invoice Date",
    "Ship To State",
    "Tax Exclusive Gross",
]


def map_amazon_rows(records: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], str]:
    logger.info(f"map_amazon_rows() called - input: records_count={len(records)}")
    invoices: List[Dict[str, Any]] = []
    seller_gstin = ""
    skipped_rows = 0
    for idx, row in enumerate(records):
        if idx == 0:
            logger.info(f"map_amazon_rows() processing row 1: {dict(list(row.items())[:5])}")
        missing = [
            field
            for field in ESSENTIAL_FIELDS
            if row.get(field) in (None, "")
        ]
        if missing:
            logger.warning(f"Row {idx + 1} missing required columns: {', '.join(missing)}. Skipping this row.")
            skipped_rows += 1
            continue
        seller_gstin = str(row.get("Seller Gstin", "")).strip() or seller_gstin
        invoices.append(
            {
                "invoice_number": str(row["Invoice Number"]).strip(),
                "invoice_date": str(row["Invoice Date"]).strip(),
                "ship_to_state": str(row["Ship To State"]).strip(),
                "principal_amount_basis": float(row.get("Tax Exclusive Gross", 0.0) or 0.0),
                "igst_tax": float(row.get("Igst Tax", 0.0) or 0.0),
                "cgst_tax": float(row.get("Cgst Tax", 0.0) or 0.0),
                "sgst_tax": float(row.get("Sgst Tax", 0.0) or 0.0),
                "igst_rate": float(row.get("Igst Rate", 0.0) or 0.0),
                # UTGST RATE IS IGNORED CURRENTY, NEED TO Include in future 
                "cgst_rate": float(row.get("Cgst Rate", 0.0) or 0.0),
                "sgst_rate": float(row.get("Sgst Rate", 0.0) or 0.0),
                "shipment_type": str(row.get("Transaction Type", "Shipment")).strip(),
                "tcs_igst_amount": float(row.get("Tcs Igst Amount", 0.0) or 0.0),
                "tcs_cgst_amount": float(row.get("Tcs Cgst Amount", 0.0) or 0.0),
                "tcs_sgst_amount": float(row.get("Tcs Sgst Amount", 0.0) or 0.0),
                # Amazon-specific fields for doc_issue classification
                "credit_note_no": str(row.get("Credit Note No", "")).strip() if row.get("Credit Note No") else "",
                "fulfillment_channel": str(row.get("Fulfillment Channel", "")).strip() if row.get("Fulfillment Channel") else "",
            }
        )
    logger.info(f"map_amazon_rows() output: invoices_count={len(invoices)}, seller_gstin={seller_gstin}, skipped_rows={skipped_rows}")
    if len(invoices) == 0:
        raise ValueError("No valid invoices found after processing. All rows were missing required fields.")
    return invoices, seller_gstin
