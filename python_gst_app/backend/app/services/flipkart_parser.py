"""Flipkart platform-specific file parsing."""
from __future__ import annotations

import logging
from typing import Any, Dict, List

import pandas as pd
from fastapi import HTTPException, UploadFile

from app.services.parser import clean_number, normalize_date

logger = logging.getLogger(__name__)

# Flipkart column name mappings (raw -> normalized)
FLIPKART_COLUMN_MAP = {
    "invoice_number": ["invoice no", "invoice number", "document no", "invoice_no"],
    "invoice_date": ["invoice date", "invoice_date", "date"],
    "order_id": ["order id", "orderid", "order_id"],
    "principal_amount_basis": [
        "net item value",
        "tax exclusive value",
        "tax exclusive gross",
        "taxable value",
        "item price",
    ],
    "igst_tax": ["igst", "igst amount", "igst_tax", "igst amount"],
    "cgst_tax": ["cgst", "cgst amount", "cgst_tax"],
    "sgst_tax": ["sgst", "sgst amount", "sgst_tax"],
    "igst_rate": ["igst rate", "igst_rate"],
    "cgst_rate": ["cgst rate", "cgst_rate"],
    "sgst_rate": ["sgst rate", "sgst_rate"],
    "ship_to_state": ["ship to state", "ship-state", "ship_to_state", "ship state"],
    "seller_gstin": ["seller gstin", "merchant gstin", "seller_gstin"],
    "shipment_type": ["transaction type", "type", "transaction_type"],
    "tcs_igst_amount": ["tcs igst amount", "tcs_igst", "tcs igst"],
    "tcs_cgst_amount": ["tcs cgst amount", "tcs_cgst", "tcs cgst"],
    "tcs_sgst_amount": ["tcs sgst amount", "tcs_sgst", "tcs sgst"],
}


def _normalize_header(header: str) -> str:
    """Normalize header for comparison."""
    return header.strip().lower().replace("-", "_").replace(" ", "_")


def _map_flipkart_headers(columns: List[str]) -> Dict[str, str]:
    """Map Flipkart raw column names to normalized field names."""
    logger.info(f"_map_flipkart_headers() called - input: columns_count={len(columns)}")
    lookup = {_normalize_header(col): col for col in columns}
    mapping: Dict[str, str] = {}
    
    for canonical, aliases in FLIPKART_COLUMN_MAP.items():
        for alias in aliases + [canonical]:
            normalized = _normalize_header(alias)
            if normalized in lookup:
                mapping[canonical] = lookup[normalized]
                break
    
    logger.info(f"_map_flipkart_headers() output: mapping_count={len(mapping)}, mapped_keys={list(mapping.keys())}")
    return mapping


def _coerce_flipkart_row(row: pd.Series, mapping: Dict[str, str]) -> Dict[str, Any]:
    """Convert a Flipkart row to normalized format."""
    logger.debug(f"_coerce_flipkart_row() called - input: row_index={row.name if hasattr(row, 'name') else 'unknown'}")
    result: Dict[str, Any] = {}
    
    for canonical, column in mapping.items():
        result[canonical] = row.get(column)
    
    # Normalize date
    result["invoice_date"] = normalize_date(result.get("invoice_date"))
    
    # Normalize numeric fields
    for key in (
        "principal_amount_basis",
        "igst_tax",
        "cgst_tax",
        "sgst_tax",
        "igst_rate",
        "cgst_rate",
        "sgst_rate",
        "tcs_igst_amount",
        "tcs_cgst_amount",
        "tcs_sgst_amount",
    ):
        result[key] = clean_number(result.get(key))
    
    # Normalize string fields
    result["shipment_type"] = (result.get("shipment_type") or "Shipment").strip()
    result["ship_to_state"] = (result.get("ship_to_state") or "").strip()
    result["seller_gstin"] = (result.get("seller_gstin") or "").strip()
    result["invoice_number"] = str(result.get("invoice_number", "")).strip() if result.get("invoice_number") else ""
    
    logger.debug(f"_coerce_flipkart_row() output: invoice_number={result.get('invoice_number')}")
    return result


def parse_flipkart_file(upload: UploadFile) -> List[Dict[str, Any]]:
    """
    Parse a Flipkart CSV/XLSX file and return normalized records.
    
    This function reads raw Flipkart files and normalizes them to the format
    expected by map_flipkart_rows().
    """
    logger.info(f"parse_flipkart_file() called - input: filename={upload.filename}")
    
    raw = upload.file.read()
    upload.file.seek(0)
    buffer = pd.io.common.BytesIO(raw)
    logger.info(f"File read - size={len(raw)} bytes")
    
    try:
        if upload.filename and upload.filename.lower().endswith(".xlsx"):
            df = pd.read_excel(buffer)
            logger.info(f"Read Excel file - rows={len(df)}, columns={len(df.columns)}")
        else:
            df = pd.read_csv(buffer)
            logger.info(f"Read CSV file - rows={len(df)}, columns={len(df.columns)}")
    except Exception as exc:
        logger.error(f"Failed to parse Flipkart file: {exc}")
        raise HTTPException(status_code=400, detail=f"Failed to parse Flipkart file: {exc}") from exc
    
    df = df.dropna(how="all")
    if df.empty:
        logger.error("Uploaded Flipkart file is empty")
        raise HTTPException(status_code=400, detail="Uploaded Flipkart file is empty.")
    
    # Map headers
    mapping = _map_flipkart_headers(list(df.columns))
    
    # Check required fields
    required_fields = {"invoice_number", "invoice_date", "principal_amount_basis"}
    missing = required_fields - mapping.keys()
    if missing:
        logger.error(f"Missing required columns in Flipkart file: {missing}")
        raise HTTPException(
            status_code=400,
            detail=f"Missing required columns in Flipkart file: {', '.join(sorted(missing))}",
        )
    
    # Normalize rows
    normalized: List[Dict[str, Any]] = []
    for _, row in df.iterrows():
        normalized.append(_coerce_flipkart_row(row, mapping))
    
    logger.info(f"parse_flipkart_file() output: records_count={len(normalized)}")
    return normalized

