"""Flipkart-specific GSTR-1 generator.

This module implements Flipkart-specific GST logic:
- All supplies are B2CS (OE) - unregistered customers through E-commerce Operator
- Sale vs Return handling (returns are negative values, netted into totals)
- Place of Supply = Customer Delivery State
- Aggregation: State-wise, GST-rate-wise, Supply-type-wise
- ECO summary with Flipkart GSTIN
"""
from __future__ import annotations

import hashlib
import itertools
import json
import logging
import re
from collections import defaultdict
from datetime import datetime
from typing import Any, Dict, List, Tuple

logger = logging.getLogger(__name__)

# Fixed Flipkart GSTIN (E-commerce Operator)
FLIPKART_GSTIN = "29AABCU9603R1ZX"  # Flipkart's GSTIN for ECO reporting

INVOICE_PATTERN = re.compile(r"^(IN|CN|FK|CRN|DN|DBN)-?(?P<num>\d+)$", re.IGNORECASE)


def round2(value: float) -> float:
    """Round to 2 decimal places."""
    return float(f"{value:.2f}")


def _generate_hash(gstr_data: Dict[str, Any]) -> str:
    """Generate hash for GSTR-1 payload."""
    # Remove hash field for hashing
    data_copy = {k: v for k, v in gstr_data.items() if k != "hash"}
    json_str = json.dumps(data_copy, sort_keys=True, separators=(",", ":"))
    return hashlib.md5(json_str.encode()).hexdigest()


def _convert_period_to_yyyy_mm(period: str | None) -> str:
    """Convert MMYYYY period to YYYY-MM format."""
    if not period:
        return datetime.utcnow().strftime("%Y-%m")
    
    if len(period) == 6 and period.isdigit():
        # MMYYYY format
        month = period[:2]
        year = period[2:]
        return f"{year}-{month}"
    elif len(period) == 7 and "-" in period:
        # Already YYYY-MM format
        return period
    else:
        # Default to current period
        return datetime.utcnow().strftime("%Y-%m")


def _generate_doc_issue(invoices: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Generate document issue summary for Flipkart.
    
    Groups documents by type (INV/CRN/DBN) and creates ranges.
    Separate groups for outward invoices, credit notes, and debit notes.
    """
    logger.info(f"_generate_doc_issue() processing {len(invoices)} invoice records")
    
    # Separate invoices, credit notes, and debit notes
    invoices_list: List[Tuple[int, str]] = []
    credit_notes_list: List[Tuple[int, str]] = []
    debit_notes_list: List[Tuple[int, str]] = []
    
    for invoice in invoices:
        invoice_number = str(invoice.get("invoice_number", "")).strip()
        event_type = str(invoice.get("event_type", "")).strip().lower()
        shipment_type = str(invoice.get("shipment_type", "")).strip().lower()
        
        # Determine document type
        is_debit_note = (
            event_type in ["debit note", "debit_note"] or
            invoice_number.upper().startswith("DN") or
            invoice_number.upper().startswith("DBN")
        )
        is_credit_note = (
            event_type in ["return", "credit note", "credit_note"] or
            invoice_number.upper().startswith("CN") or
            invoice_number.upper().startswith("CRN")
        )
        
        # Extract number
        match = INVOICE_PATTERN.match(invoice_number)
        if match:
            num = int(match.group("num"))
        else:
            # Try to extract number from end
            try:
                num = int(''.join(filter(str.isdigit, invoice_number)) or 0)
            except (ValueError, TypeError):
                num = 0
        
        if is_debit_note:
            debit_notes_list.append((num, invoice_number))
        elif is_credit_note:
            credit_notes_list.append((num, invoice_number))
        else:
            invoices_list.append((num, invoice_number))
    
    doc_det = []
    
    # Process outward invoices
    if invoices_list:
        sorted_invoices = sorted(invoices_list, key=lambda x: x[0])
        for _, group in itertools.groupby(
            enumerate(sorted_invoices), lambda kv: kv[0] - kv[1][0]
        ):
            group_list = list(group)
            seq = [str(item[1][0]).zfill(3) for item in group_list]
            logger.info(f"Processing outward invoices: {seq}")
            doc_det.append({
                "doc_typ": "INV",
                "from": f"IN-{seq[0]}" if seq else "IN-000",
                "to": f"IN-{seq[-1]}" if seq else "IN-000",
                "totnum": len(seq),
                "cancel": 0,
                "net_issue": len(seq),
            })
    
    # Process credit notes
    if credit_notes_list:
        sorted_cns = sorted(credit_notes_list, key=lambda x: x[0])
        for _, group in itertools.groupby(
            enumerate(sorted_cns), lambda kv: kv[0] - kv[1][0]
        ):
            group_list = list(group)
            seq = [str(item[1][0]).zfill(3) for item in group_list]
            logger.info(f"Processing credit notes: {seq}")
            doc_det.append({
                "doc_typ": "CRN",
                "from": f"CN-{seq[0]}" if seq else "CN-000",
                "to": f"CN-{seq[-1]}" if seq else "CN-000",
                "totnum": len(seq),
                "cancel": 0,
                "net_issue": len(seq),
            })
    
    # Process debit notes
    if debit_notes_list:
        sorted_dns = sorted(debit_notes_list, key=lambda x: x[0])
        for _, group in itertools.groupby(
            enumerate(sorted_dns), lambda kv: kv[0] - kv[1][0]
        ):
            group_list = list(group)
            seq = [str(item[1][0]).zfill(3) for item in group_list]
            doc_det.append({
                "doc_typ": "DBN",
                "from": f"DN-{seq[0]}" if seq else "DN-000",
                "to": f"DN-{seq[-1]}" if seq else "DN-000",
                "totnum": len(seq),
                "cancel": 0,
                "net_issue": len(seq),
            })
    
    logger.info(f"_generate_doc_issue() generated {len(doc_det)} doc_det entries")
    return doc_det


def generate_flipkart_gstr1(
    invoices: List[Dict[str, Any]],
    seller_gstin: str,
    period: str | None,
) -> Dict[str, Any]:
    """
    Generate Flipkart-specific GSTR-1.
    
    Flipkart-specific logic:
    - All supplies are B2CS (OE) - unregistered customers
    - Returns are negative values, netted into state-wise totals
    - Place of Supply = Customer Delivery State
    - Aggregation: State-wise, GST-rate-wise, Supply-type-wise (INTRA/INTER)
    - ECO summary with Flipkart GSTIN
    
    Args:
        invoices: Normalized invoice records (can have negative values for returns)
        seller_gstin: Seller's GSTIN
        period: Period in MMYYYY format (converted to YYYY-MM)
    
    Returns:
        GSTR-1 JSON structure compliant with GST portal
    """
    logger.info(f"generate_flipkart_gstr1() called - input: invoices_count={len(invoices)}, seller_gstin={seller_gstin}, period={period}")
    
    seller_state = (seller_gstin or "27")[:2]
    fp = _convert_period_to_yyyy_mm(period)
    
    # Aggregate B2CS data: (sply_ty, rate, pos) -> totals
    # Key: (supply_type, rate, pos_code)
    b2cs_map: Dict[Tuple[str, float, str], Dict[str, float]] = defaultdict(
        lambda: {"txval": 0.0, "iamt": 0.0, "camt": 0.0, "samt": 0.0, "csamt": 0.0}
    )
    
    # Process all invoices to build B2CS aggregation
    # ECO will be derived FROM B2CS, not from raw invoices
    for row in invoices:
        # Values can be negative for returns
        txval = float(row.get("principal_amount_basis", 0.0))
        igst_tax = float(row.get("igst_tax", 0.0))
        cgst_tax = float(row.get("cgst_tax", 0.0))
        sgst_tax = float(row.get("sgst_tax", 0.0))
        
        # Get supply type and POS (already calculated in parser)
        sply_ty = row.get("sply_ty", "INTER")
        pos = row.get("pos", "00")
        
        # Calculate rate (use absolute values for rate, but preserve sign for amounts)
        igst_rate = abs(float(row.get("igst_rate", 0.0)))
        cgst_rate = abs(float(row.get("cgst_rate", 0.0)))
        sgst_rate = abs(float(row.get("sgst_rate", 0.0)))
        rate = igst_rate if igst_rate > 0 else (cgst_rate + sgst_rate)
        rate_key = round(rate * 100, 2)  # Convert to percentage * 100
        
        # Aggregate by (sply_ty, rate, pos)
        key = (sply_ty, rate_key, pos)
        bucket = b2cs_map[key]
        
        # Add values (negative for returns are already included)
        bucket["txval"] += txval
        if sply_ty == "INTER":
            bucket["iamt"] += igst_tax
        else:
            bucket["camt"] += cgst_tax
            bucket["samt"] += sgst_tax
    
    # Build B2CS array
    # Include ALL non-zero net values (including negative rows where returns exceed sales)
    # Negative state rows must be preserved as per GST law
    b2cs = []
    for key, values in b2cs_map.items():
        sply_ty, rate, pos = key
        
        # Include all non-zero net values (negative values are valid and mandatory)
        net_txval = round2(values["txval"])
        net_iamt = round2(values["iamt"])
        net_camt = round2(values["camt"])
        net_samt = round2(values["samt"])
        
        # Skip only if all values are exactly zero
        if net_txval == 0.0 and net_iamt == 0.0 and net_camt == 0.0 and net_samt == 0.0:
            continue
        
        data = {
            "sply_ty": sply_ty,
            "rt": rate,
            "typ": "OE",  # All Flipkart supplies are OE (E-commerce Operator)
            "pos": pos,
            "txval": net_txval,  # Can be negative if returns exceed sales
        }
        
        if sply_ty == "INTER":
            data.update({
                "iamt": net_iamt,  # Can be negative if returns exceed sales
                "camt": 0.0,
                "samt": 0.0,
                "csamt": 0.0,
            })
        else:
            data.update({
                "iamt": 0.0,
                "camt": net_camt,  # Can be negative if returns exceed sales
                "samt": net_samt,  # Can be negative if returns exceed sales
                "csamt": 0.0,
            })
        
        b2cs.append(data)
    
    # ECO (Table 14) MUST be derived ONLY from final B2CS aggregation
    # ECO is a summary of outward supplies, not a transaction category
    # Calculate ECO by summing all B2CS values
    eco_suppval = sum(row["txval"] for row in b2cs)
    eco_igst = sum(row["iamt"] for row in b2cs)
    eco_cgst = sum(row["camt"] for row in b2cs)
    eco_sgst = sum(row["samt"] for row in b2cs)
    eco_cess = 0.0  # Cess is always zero for Flipkart
    
    # ECO taxval equals suppval (base taxable amount)
    eco_taxval = eco_suppval
    
    # Log ECO derivation for debugging
    logger.info(f"ECO derived from B2CS: suppval={eco_suppval:.2f}, igst={eco_igst:.2f}, cgst={eco_cgst:.2f}, sgst={eco_sgst:.2f}")
    
    # Build Summary for Supplies through ECO (Table 14)
    # ECO is derived ONLY from B2CS totals (mandatory GST rule)
    # Nature of Supply: "Liable to collect tax u/s 52 (TCS)"
    supeco = {
        "clttx": [
            {
                "supgstin": FLIPKART_GSTIN,  # Flipkart's GSTIN as E-commerce Operator
                "suppval": round2(eco_suppval),  # Sum of all B2CS.txval
                "taxval": round2(eco_taxval),  # Equals suppval
                "igst": round2(eco_igst),  # Sum of all B2CS.iamt
                "cgst": round2(eco_cgst),  # Sum of all B2CS.camt
                "sgst": round2(eco_sgst),  # Sum of all B2CS.samt
                "cess": round2(eco_cess),  # Always 0 for Flipkart
            }
        ]
    }
    
    # Generate document issue summary
    doc_issue = {"doc_det": _generate_doc_issue(invoices)}
    
    # Build final GSTR-1 structure
    result = {
        "gstin": seller_gstin or "27ABCDE1234F1Z5",
        "fp": fp,
        "version": "GSTFLOW-AUTOMATOR-1.0.0",
        "hash": "",  # Will be calculated after
        "b2cs": b2cs,
        "supeco": supeco,
        "doc_issue": doc_issue,
    }
    
    # Calculate hash
    result["hash"] = _generate_hash(result)
    
    logger.info(f"generate_flipkart_gstr1() output: gstin={result['gstin']}, fp={result['fp']}, b2cs_count={len(b2cs)}, doc_issue_count={len(doc_issue.get('doc_det', []))}")
    logger.info(f"ECO Summary (derived from B2CS): suppval={eco_suppval:.2f}, igst={eco_igst:.2f}, cgst={eco_cgst:.2f}, sgst={eco_sgst:.2f}")
    
    return result



def combine_lsts(key, *args):
    res=dict()
    lst=[]
    for i in args:
        lst.extend(i[key])
    res[key]=lst
    return res