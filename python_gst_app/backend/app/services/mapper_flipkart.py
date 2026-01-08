"""Flipkart mapping helpers."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Tuple

logger = logging.getLogger(__name__)

ESSENTIAL_FIELDS = [
    "invoice_number",
    "invoice_date",
    "ship_to_state",
    "principal_amount_basis",
]


def map_flipkart_rows(records: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], str]:
    logger.info(f"map_flipkart_rows() called - input: records_count={len(records)}")
    invoices: List[Dict[str, Any]] = []
    seller_gstin = ""
    for idx, row in enumerate(records):
        missing = [
            field
            for field in ESSENTIAL_FIELDS
            if row.get(field) in (None, "")
        ]
        if missing:
            raise ValueError(f"Row {idx + 1} missing required columns: {', '.join(missing)}")
        seller_gstin = row.get("seller_gstin") or seller_gstin
        invoices.append(
            {
                "invoice_number": row["invoice_number"],
                "invoice_date": row["invoice_date"],
                "ship_to_state": row["ship_to_state"],
                "principal_amount_basis": row["principal_amount_basis"],
                "igst_tax": row.get("igst_tax", 0.0),
                "cgst_tax": row.get("cgst_tax", 0.0),
                "sgst_tax": row.get("sgst_tax", 0.0),
                "igst_rate": row.get("igst_rate", 0.0),
                "cgst_rate": row.get("cgst_rate", 0.0),
                "sgst_rate": row.get("sgst_rate", 0.0),
                "shipment_type": row.get("shipment_type", "Shipment"),
                "tcs_igst_amount": row.get("tcs_igst_amount", 0.0),
                "tcs_cgst_amount": row.get("tcs_cgst_amount", 0.0),
                "tcs_sgst_amount": row.get("tcs_sgst_amount", 0.0),
            }
        )
    logger.info(f"map_flipkart_rows() output: invoices_count={len(invoices)}, seller_gstin={seller_gstin}")
    return invoices, seller_gstin
