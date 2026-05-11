"""Flipkart Tax Report Excel parser.

Parses Flipkart Sales Report / Tax Report Excel files and extracts
transaction data for GSTR-1 generation.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List

import pandas as pd
from fastapi import HTTPException, UploadFile

from app.services.parser import clean_number, normalize_date, STATE_CODE_MAP

logger = logging.getLogger(__name__)

# Flipkart Tax Report column mappings
FLIPKART_TAX_REPORT_COLUMNS = {
    "seller_gstin": ["seller gstin", "seller_gstin", "gstin"],
    "event_type": ["event type", "event_type", "type", "transaction type"],
    "buyer_invoice_id": [
        "buyer invoice id", 
        "buyer_invoice_id",
        "Buyer Invoice ID",
        "Buyer Invoice Id",
        "BUYER INVOICE ID",
        "Buyer Invoice ID",
        "invoice number",
        "Invoice Number",
        "INVOICE NUMBER",
        "invoice id",
        "Invoice ID",
        "Invoice Id",
        "invoice no",
        "Invoice No",
        "id",
        "ID",
        "Id",
        "invoice_number",
        "Invoice_Number",
        "Order ID"
    ],
    "buyer_invoice_date": ["buyer invoice date", "buyer_invoice_date", "invoice date", "date"],
    "customer_billing_state": ["customer billing state", "customer_billing_state", "billing state"],
    "customer_delivery_state": ["customer delivery state", "customer_delivery_state", "customer's delivery state", "delivery state", "ship to state"],
    "taxable_value": ["taxable value", "taxable_value", "net item value", "principal amount"],
    "igst_amount": ["igst amount", "igst_amount", "igst"],
    "cgst_amount": ["cgst amount", "cgst_amount", "cgst"],
    "sgst_amount": ["sgst amount", "sgst_amount", "sgst"],
    "order_id": ["order id", "order_id", "orderid"],
}


def _normalize_header(header: str) -> str:
    """Normalize header for comparison."""
    return header.strip().lower().replace("-", "_").replace(" ", "_").replace("'", "")


def _map_flipkart_columns(columns: List[str]) -> Dict[str, str]:
    """Map Flipkart Tax Report column names to normalized field names."""
    logger.info(f"_map_flipkart_columns() called - input: columns_count={len(columns)}")
    logger.info(f"Actual column names: {list(columns)}")
    lookup = {_normalize_header(col): col for col in columns}
    logger.info(f"Normalized lookup keys: {list(lookup.keys())}")
    mapping: Dict[str, str] = {}
    
    for canonical, aliases in FLIPKART_TAX_REPORT_COLUMNS.items():
        for alias in aliases + [canonical]:
            normalized = _normalize_header(alias)
            if normalized in lookup:
                mapping[canonical] = lookup[normalized]
                logger.info(f"Mapped '{lookup[normalized]}' -> '{canonical}' (via alias '{alias}')")
                break
    
    logger.info(f"_map_flipkart_columns() output: mapping_count={len(mapping)}, mapped_keys={list(mapping.keys())}")
    return mapping


def _parse_flipkart_row(row: pd.Series, mapping: Dict[str, str], seller_state: str, seller_gstin: str) -> Dict[str, Any]:
    """Parse a single Flipkart Tax Report row into normalized format."""
    logger.debug(f"_parse_flipkart_row() called - input: row_index={row.name if hasattr(row, 'name') else 'unknown'}")
    
    # Extract event type
    event_type = str(row.get(mapping.get("event_type", ""), "")).strip().lower()
    
    # Skip cancellations before invoice
    if event_type in ["cancellation", "cancel"]:
        logger.debug(f"Skipping cancellation row: {row.name}")
        return None
    
    # Determine sign: 
    # - Sale = positive
    # - Return/Credit Note = negative (netted into B2CS)
    # - Debit Note = positive (added to B2CS)
    is_return = event_type in ["return", "credit note", "credit_note"]
    is_debit_note = event_type in ["debit note", "debit_note"]
    sign = -1 if is_return else 1  # Debit notes are positive (sign = 1)
    
    # Extract values
    taxable_value = clean_number(row.get(mapping.get("taxable_value", ""), 0)) * sign
    igst_amount = clean_number(row.get(mapping.get("igst_amount", ""), 0)) * sign
    cgst_amount = clean_number(row.get(mapping.get("cgst_amount", ""), 0)) * sign
    sgst_amount = clean_number(row.get(mapping.get("sgst_amount", ""), 0)) * sign
    
    # Calculate rates (use absolute values for rate calculation)
    igst_rate = 0.0
    cgst_rate = 0.0
    sgst_rate = 0.0
    
    abs_taxable = abs(taxable_value)
    if abs_taxable > 0:
        abs_igst = abs(igst_amount)
        abs_cgst = abs(cgst_amount)
        abs_sgst = abs(sgst_amount)
        
        if abs_igst > 0:
            igst_rate = round((abs_igst / abs_taxable) * 100, 2)
        elif abs_cgst > 0 or abs_sgst > 0:
            cgst_rate = round((abs_cgst / abs_taxable) * 100, 2) if abs_cgst > 0 else 0.0
            sgst_rate = round((abs_sgst / abs_taxable) * 100, 2) if abs_sgst > 0 else 0.0
    
    # Place of Supply = Customer Delivery State
    delivery_state = str(row.get(mapping.get("customer_delivery_state", ""), "")).strip()
    pos_code = _determine_pos(delivery_state)
    
    # Determine supply type (INTRA/INTER)
    sply_ty = "INTRA" if pos_code == seller_state else "INTER"
    
    result = {
        "invoice_number": str(row.get(mapping.get("buyer_invoice_id", ""), "")).strip(),
        "invoice_date": normalize_date(row.get(mapping.get("buyer_invoice_date", ""))),
        "ship_to_state": delivery_state,
        "principal_amount_basis": taxable_value,  # Can be negative for returns
        "igst_tax": igst_amount,  # Can be negative for returns
        "cgst_tax": cgst_amount,  # Can be negative for returns
        "sgst_tax": sgst_amount,  # Can be negative for returns
        "igst_rate": igst_rate,
        "cgst_rate": cgst_rate,
        "sgst_rate": sgst_rate,
        "shipment_type": "Sale" if sign > 0 else "Return",
        "event_type": event_type,
        "sply_ty": sply_ty,
        "pos": pos_code,
        "seller_gstin": seller_gstin,  # Include seller GSTIN in each record
    }
    
    logger.debug(f"_parse_flipkart_row() output: invoice_number={result['invoice_number']}, txval={result['principal_amount_basis']}, event_type={event_type}")
    return result


def _determine_pos(state_name: str) -> str:
    """Determine POS code from state name."""
    normalized = state_name.strip().lower()
    return STATE_CODE_MAP.get(normalized, "00")


def parse_flipkart_tax_report(upload: UploadFile) -> List[Dict[str, Any]]:
    """
    Parse Flipkart Tax Report Excel file.
    
    Reads BOTH "Sales Report" and "Cash Back Report" sheets,
    combines them into a unified dataset, then processes.
    
    Handles:
    - Sales (positive values)
    - Returns (negative values)
    - Cashback adjustments (value adjustments)
    - Cancellations (ignored)
    
    Returns normalized records ready for GSTR-1 generation.
    """
    logger.info(f"parse_flipkart_tax_report() called - input: filename={upload.filename}")
    
    raw = upload.file.read()
    upload.file.seek(0)
    buffer = pd.io.common.BytesIO(raw)
    logger.info(f"File read - size={len(raw)} bytes")
    
    # Read BOTH sheets: Sales Report and Cash Back Report
    sales_df = None
    cashback_df = None
    
    try:
        # Try to read "Sales Report" sheet
        try:
            buffer.seek(0)
            sales_df = pd.read_excel(buffer, sheet_name="Sales Report")
            sales_df = sales_df.dropna(how="all")
            logger.info(f"Read 'Sales Report' sheet - rows={len(sales_df)}, columns={len(sales_df.columns)}")
        except (ValueError, KeyError) as e:
            logger.info(f"Sales Report sheet not found: {e}")
            sales_df = None
        
        # Try to read "Cash Back Report" sheet
        try:
            buffer.seek(0)
            cashback_df = pd.read_excel(buffer, sheet_name="Cash Back Report")
            cashback_df = cashback_df.dropna(how="all")
            logger.info(f"Read 'Cash Back Report' sheet - rows={len(cashback_df)}, columns={len(cashback_df.columns)}")
        except (ValueError, KeyError) as e:
            logger.info(f"Cash Back Report sheet not found: {e}")
            cashback_df = None
        
        # If neither sheet found, fallback to first sheet
        if sales_df is None and cashback_df is None:
            buffer.seek(0)
            df = pd.read_excel(buffer, sheet_name=0)
            df = df.dropna(how="all")
            logger.info(f"Neither sheet found, falling back to first sheet - rows={len(df)}, columns={len(df.columns)}")
            sales_df = df
            cashback_df = None
        
    except Exception as exc:
        logger.error(f"Failed to parse Flipkart Excel file: {exc}")
        raise HTTPException(status_code=400, detail=f"Failed to parse Flipkart Excel file: {exc}") from exc
    
    # Combine both sheets into unified dataset
    combined_dfs = []
    if sales_df is not None and not sales_df.empty:
        combined_dfs.append(sales_df)
    if cashback_df is not None and not cashback_df.empty:
        combined_dfs.append(cashback_df)
    
    if not combined_dfs:
        logger.error("Uploaded Flipkart file is empty")
        raise HTTPException(status_code=400, detail="Uploaded Flipkart file is empty.")
    
    # Combine dataframes (both should have same structure after normalization)
    df = pd.concat(combined_dfs, ignore_index=True)
    logger.info(f"Combined dataset - total rows={len(df)} (Sales: {len(sales_df) if sales_df is not None else 0}, Cashback: {len(cashback_df) if cashback_df is not None else 0})")
    
    # Map headers (both sheets should use same column mapping)
    mapping = _map_flipkart_columns(list(df.columns))
    
    # Check required fields
    required_fields = {"seller_gstin", "buyer_invoice_id", "buyer_invoice_date", "customer_delivery_state", "taxable_value"}
    missing = required_fields - mapping.keys()
    if missing:
        logger.error(f"Missing required columns in Flipkart file: {missing}")
        raise HTTPException(
            status_code=400,
            detail=f"Missing required columns in Flipkart file: {', '.join(sorted(missing))}",
        )
    
    # Extract seller GSTIN and state from rows (prefer Sales Report if available)
    seller_gstin = ""
    source_df = sales_df if sales_df is not None and not sales_df.empty else df
    for idx, row in source_df.iterrows():
        gstin_col = mapping.get("seller_gstin")
        if gstin_col:
            gstin_value = str(row.get(gstin_col, "")).strip()
            if gstin_value and len(gstin_value) >= 15:
                seller_gstin = gstin_value
                break
    
    if not seller_gstin:
        raise HTTPException(
            status_code=400,
            detail="Seller GSTIN not found in Flipkart file. Please ensure 'Seller GSTIN' column exists.",
        )
    
    seller_state = seller_gstin[:2] if len(seller_gstin) >= 2 else "27"
    logger.info(f"Seller GSTIN: {seller_gstin}, Seller State: {seller_state}")
    
    # Parse all rows from combined dataset
    normalized: List[Dict[str, Any]] = []
    skipped_count = 0
    
    for idx, row in df.iterrows():
        parsed = _parse_flipkart_row(row, mapping, seller_state, seller_gstin)
        if parsed is None:
            skipped_count += 1
            continue
        normalized.append(parsed)
    
    logger.info(f"parse_flipkart_tax_report() output: records_count={len(normalized)}, skipped_count={skipped_count}")
    return normalized

