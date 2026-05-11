"""Flipkart GSTR-1 Excel exporter.

Generates human-readable Excel file with:
- B2CS (OE) table
- Summary for Supplies through ECO (Table 14)
- Document Issue Summary
"""
from __future__ import annotations

import io
import logging
from typing import Any, Dict, List

import pandas as pd

logger = logging.getLogger(__name__)


def build_flipkart_excel_bytes(
    raw_inputs: List[Dict[str, Any]] | None,
    normalized_rows: List[Dict[str, Any]] | None,
    gstr1_payload: Dict[str, Any],
) -> bytes:
    """
    Build Excel file for Flipkart GSTR-1 output.
    
    Creates sheets:
    1. B2CS - B2CS (OE) table with state-wise, rate-wise aggregation
    2. ECO_Summary - Summary for Supplies through ECO (Table 14)
    3. Doc_Issue - Document Issue Summary
    4. RawInputs (optional) - Original input data
    5. Normalized (optional) - Normalized transaction data
    """
    logger.info(f"build_flipkart_excel_bytes() called - input: raw_inputs_count={len(raw_inputs) if raw_inputs else 0}, normalized_rows_count={len(normalized_rows) if normalized_rows else 0}")
    
    buffer = io.BytesIO()
    
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        # Sheet 1: B2CS (OE) Table
        b2cs_data = gstr1_payload.get("b2cs", [])
        if b2cs_data:
            b2cs_df = pd.DataFrame(b2cs_data)
            b2cs_df.to_excel(writer, sheet_name="B2CS", index=False)
            logger.info(f"Created B2CS sheet with {len(b2cs_data)} rows")
        
        # Sheet 2: Summary for Supplies through ECO (Table 14)
        supeco_data = gstr1_payload.get("supeco", {}).get("clttx", [])
        if supeco_data:
            eco_df = pd.DataFrame(supeco_data)
            eco_df.to_excel(writer, sheet_name="ECO_Summary", index=False)
            logger.info(f"Created ECO_Summary sheet with {len(supeco_data)} rows")
        
        # Sheet 3: Document Issue Summary
        doc_issue_data = gstr1_payload.get("doc_issue", {}).get("doc_det", [])
        if doc_issue_data:
            doc_df = pd.DataFrame(doc_issue_data)
            doc_df.to_excel(writer, sheet_name="Doc_Issue", index=False)
            logger.info(f"Created Doc_Issue sheet with {len(doc_issue_data)} rows")
        
        # Sheet 4: Raw Inputs (if provided)
        if raw_inputs:
            raw_df = pd.DataFrame(raw_inputs)
            raw_df.to_excel(writer, sheet_name="RawInputs", index=False)
            logger.info(f"Created RawInputs sheet with {len(raw_inputs)} rows")
        
        # Sheet 5: Normalized Data (if provided)
        if normalized_rows:
            norm_df = pd.DataFrame(normalized_rows)
            norm_df.to_excel(writer, sheet_name="Normalized", index=False)
            logger.info(f"Created Normalized sheet with {len(normalized_rows)} rows")
        
        # Sheet 6: Summary
        summary_data = {
            "Seller GSTIN": [gstr1_payload.get("gstin", "")],
            "Period": [gstr1_payload.get("fp", "")],
            "Total B2CS Entries": [len(b2cs_data)],
            "Total ECO Entries": [len(supeco_data)],
            "Total Documents": [sum(doc.get("totnum", 0) for doc in doc_issue_data)],
        }
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name="Summary", index=False)
    
    result = buffer.getvalue()
    logger.info(f"build_flipkart_excel_bytes() output: buffer_size={len(result)} bytes")
    return result

