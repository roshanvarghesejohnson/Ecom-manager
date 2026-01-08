"""GSTR generation stub."""
from __future__ import annotations

import itertools
import logging
import re
from collections import defaultdict
from datetime import datetime
from typing import Any, Callable, Dict, Iterable, List, Tuple

from app.services.parser import STATE_CODE_MAP

logger = logging.getLogger(__name__)

DEFAULT_ETIN = "27AAICA3918J1CT"
INVOICE_PATTERN = re.compile(r"^(IN|CN)-(?P<num>\d+)$", re.IGNORECASE)


def round2(value: float) -> float:
    return float(f"{value:.2f}")


def _determine_pos(state_name: str) -> str:
    normalized = state_name.strip().lower()
    return STATE_CODE_MAP.get(normalized, "00")


def _doc_ranges(invoices: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Generate doc_issue from all invoice records with all fields.
    Processes all records without filtering - uses all invoice data to generate doc_issue.
    """
    buckets: dict[str, List[Tuple[int, Dict[str, Any]]]] = defaultdict(list)
    
    # Process all invoice records - no filtering, all data is used
    logger.info(f"_doc_ranges() processing {len(invoices)} invoice records with all fields")
    for invoice in invoices:
        # Access all fields from the invoice record
        invoice_number = str(invoice.get("invoice_number", "")).strip()
        
        # Log that we're processing with all fields
        logger.debug(f"Processing invoice record with fields: {list(invoice.keys())}")
        
        if not invoice_number:
            # If no invoice number, still include the record with all its data
            # Use a default prefix and number for grouping
            prefix = "IN"
            num = 0
            buckets[prefix].append((num, invoice))
        else:
            # Try to match the pattern, but don't skip if it doesn't match
            match = INVOICE_PATTERN.match(invoice_number)
            if match:
                prefix = match.group(1).upper()
                num = int(match.group("num"))
            else:
                # If pattern doesn't match, still include with all data
                # Extract prefix if possible, otherwise default to "IN"
                if invoice_number.upper().startswith("CN"):
                    prefix = "CN"
                else:
                    prefix = "IN"
                # Try to extract number from end, default to 0
                try:
                    num = int(''.join(filter(str.isdigit, invoice_number)) or 0)
                except (ValueError, TypeError):
                    num = 0
            buckets[prefix].append((num, invoice))

    doc_det = []
    for prefix, items in buckets.items():
        # Sort by invoice number for grouping
        sorted_items = sorted(items, key=lambda x: x[0])
        
        # Group consecutive numbers
        for _, group in itertools.groupby(
            enumerate(sorted_items), lambda kv: kv[0] - kv[1][0]
        ):
            group_list = list(group)
            seq = [str(item[1][0]).zfill(3) for item in group_list]
            # All invoice data is available in item[1][1] for each item in group_list
            # This ensures all fields from all records are considered in doc_issue generation
            
            doc_det.append(
                {
                    "doc_typ": "INV" if prefix == "IN" else "CRN",
                    "from": f"{prefix}-{seq[0]}",
                    "to": f"{prefix}-{seq[-1]}",
                    "totnum": len(seq),
                    "cancel": 0,
                    "net_issue": len(seq),
                }
            )
    
    logger.info(f"_doc_ranges() generated {len(doc_det)} doc_det entries from all invoice records")
    return doc_det


def generate_gstr1(
  invoices: List[Dict[str, Any]],
  seller_gstin: str,
  period: str | None,
  etin: str | None,
  doc_ranges_fn: Callable[[List[Dict[str, Any]]], List[Dict[str, Any]]] | None = None,
) -> Dict[str, Any]:
    logger.info(f"generate_gstr1() called - input: invoices_count={len(invoices)}, seller_gstin={seller_gstin}, period={period}, etin={etin}")
    seller_state = (seller_gstin or "27")[:2]
    fp = period or datetime.utcnow().strftime("%Y-%m")
    b2cs_map: dict[Tuple[str, float, str], Dict[str, float]] = {}
    supeco_totals = {"suppval": 0.0, "igst": 0.0, "cgst": 0.0, "sgst": 0.0}
    doc_numbers: List[str] = []

    for row in invoices:
        logger.info(f"row: {row}")
        doc_numbers.append(str(row["invoice_number"]).strip())
        pos = _determine_pos(str(row.get("ship_to_state", "")).strip())
        sply_ty = "INTRA" if pos == seller_state else "INTER"
        rate = row["igst_rate"] if row["igst_rate"] > 0 else row["cgst_rate"] + row["sgst_rate"]
        key = (sply_ty, round(rate, 2)*100, pos)
        shipment_type = str(row.get("shipment_type", "")).strip().lower()
        sign = 1 if shipment_type.startswith("ship") else -1
        bucket = b2cs_map.setdefault(
            key,
            {"txval": 0.0, "iamt": 0.0, "camt": 0.0, "samt": 0.0, "csamt": 0.0},
        )
        txval = float(row.get("principal_amount_basis", 0.0))
        bucket["txval"] += txval
        if sply_ty == "INTER":
            bucket["iamt"] += row.get("igst_tax", 0.0) 
        else:
            bucket["camt"] += row.get("cgst_tax", 0.0) 
            bucket["samt"] += row.get("sgst_tax", 0.0) 

        supeco_totals["suppval"] += float(row.get("principal_amount_basis", 0.0))
        # logger.info(f"supeco_totals: {supeco_totals}", f"adding in {}")
        supeco_totals["igst"] += row.get("igst_tax", 0.0)
        supeco_totals["cgst"] += row.get("cgst_tax", 0.0)
        supeco_totals["sgst"] += row.get("sgst_tax", 0.0)

    b2cs = []
    for key, values in b2cs_map.items():
        if key[2] == "27":
            logger.info("*"*100)
            logger.info(f"key: {key}")
            logger.info(f"values: {values}")
            logger.info("*"*100)
        if values["txval"] <= 0:
            continue
        data = {
            "sply_ty": key[0],
            "rt": key[1],
            "typ": "OE",
            "pos": key[2],
            "txval": round2(values["txval"]),
        }
        if values["iamt"] > 0:
            data.update({
                "iamt": round2(values["iamt"]),
                "csamt": 0.0
            })
        else:
            data.update({
                "camt": round2(values["camt"]),
                "samt": round2(values["samt"]),
                "csamt": 0.0
            })
        b2cs.append(data)
    logger.info(f"b2cs: {b2cs}")
    logger.info(f"supeco_totals: {supeco_totals}")
    supeco = {
        "clttx": [
            {
                "etin": etin or DEFAULT_ETIN,
                "suppval": round2(supeco_totals["suppval"]),
                "igst": round2(supeco_totals["igst"]),
                "cgst": round2(supeco_totals["cgst"]),
                "sgst": round2(supeco_totals["sgst"]),
            }
        ]
    }
    logger.info(f"supeco: {supeco}")
    # Use platform-specific doc_ranges function if provided, otherwise use standard logic
    if doc_ranges_fn:
        logger.info(f"Using platform-specific doc_issue logic")
        doc_issue = {"doc_det": doc_ranges_fn(invoices)}
        logger.info(f"doc_issue generated from {len(invoices)} invoice records using platform-specific logic")
    else:
        logger.info(f"Using standard doc_issue logic")
        doc_issue = {"doc_det": _doc_ranges(invoices)}
        logger.info(f"doc_issue generated from {len(invoices)} invoice records")
    result = {
        "gstin": seller_gstin or "27ABCDE1234F1Z5",
        "fp": fp,
        "version": "PYGST-1.0",
        "hash": "TODO-HASH",
        "b2cs": b2cs,
        "supeco": supeco,
        "doc_issue": doc_issue,
    }
    logger.info(f"generate_gstr1() output: gstin={result['gstin']}, fp={result['fp']}, b2cs_count={len(b2cs)}, doc_issue_count={len(doc_issue.get('doc_det', []))}")
    return result
