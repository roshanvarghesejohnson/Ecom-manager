"""Amazon platform-specific document issue parsing."""
from __future__ import annotations

import itertools
import logging
import re
from collections import defaultdict
from typing import Any, Dict, List, Tuple

logger = logging.getLogger(__name__)

# Pattern for matching invoice numbers like IN-001, CN-002
INVOICE_PATTERN = re.compile(r"^(IN|CN)-(?P<num>\d+)$", re.IGNORECASE)


def doc_ranges_amazon(invoices: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Generate hierarchical doc_issue for Amazon platform.
    All INV invoices are combined into ONE docs entry.
    All BOM invoices are grouped into a SEPARATE docs entry.
    Both are in the same doc_det with doc_typ "Invoices for outward supply".
    """
    logger.info(f"doc_ranges_amazon() processing {len(invoices)} invoice records")
    
    # Classify invoices by invoice_number prefix: INV, BOM, or Credit Notes
    inv_invoices: List[Tuple[str, int, Dict[str, Any]]] = []  # (full_number, num, invoice)
    bom_invoices: List[Tuple[str, int, Dict[str, Any]]] = []  # (full_number, num, invoice)
    crn_invoices: List[Tuple[str, int, Dict[str, Any]]] = []  # Credit Notes
    
    for invoice in invoices:
        credit_note_no = str(invoice.get("credit_note_no", "")).strip()
        invoice_number = str(invoice.get("invoice_number", "")).strip()
        
        # Determine document classification - Credit Notes first
        if credit_note_no:
            # Credit Note - use Credit Note No
            doc_number = credit_note_no
            match = INVOICE_PATTERN.match(doc_number)
            if match:
                prefix = match.group(1).upper()
                num = int(match.group("num"))
            else:
                prefix = "CN"
                try:
                    num = int(''.join(filter(str.isdigit, doc_number)) or 0)
                except (ValueError, TypeError):
                    num = 0
            crn_invoices.append((doc_number, num, invoice))
        else:
            # Classify by invoice_number prefix
            invoice_upper = invoice_number.upper()
            if invoice_upper.startswith("INV"):
                # INV invoice - extract number
                try:
                    # Extract numeric part after "INV"
                    num_str = ''.join(filter(str.isdigit, invoice_number.replace("INV", "", 1)))
                    num = int(num_str) if num_str else 0
                except (ValueError, TypeError):
                    num = 0
                inv_invoices.append((invoice_number, num, invoice))
            elif invoice_upper.startswith("BOM"):
                # BOM invoice - extract number
                try:
                    # Extract numeric part after "BOM"
                    num_str = ''.join(filter(str.isdigit, invoice_number.replace("BOM", "", 1)))
                    num = int(num_str) if num_str else 0
                except (ValueError, TypeError):
                    num = 0
                bom_invoices.append((invoice_number, num, invoice))
            else:
                # Default to INV if pattern doesn't match
                match = INVOICE_PATTERN.match(invoice_number)
                if match:
                    prefix = match.group(1).upper()
                    num = int(match.group("num"))
                    if prefix == "IN" or invoice_upper.startswith("IN"):
                        inv_invoices.append((invoice_number, num, invoice))
                    else:
                        # Other prefixes default to INV
                        inv_invoices.append((invoice_number, num, invoice))
                else:
                    # No pattern match, default to INV
                    try:
                        num = int(''.join(filter(str.isdigit, invoice_number)) or 0)
                    except (ValueError, TypeError):
                        num = 0
                    inv_invoices.append((invoice_number, num, invoice))
    
    doc_det = []
    doc_num_counter = 1
    
    # Combine all INV invoices into ONE docs entry
    inv_docs = []
    if inv_invoices:
        # Sort all INV invoices by number
        sorted_inv = sorted(inv_invoices, key=lambda x: x[1])
        
        # Get all invoice numbers for range calculation
        inv_numbers = [item[0] for item in sorted_inv]
        
        if inv_numbers:
            # Use actual invoice numbers for from/to (lowest and highest)
            from_inv = inv_numbers[0]  # First (lowest) invoice number
            to_inv = inv_numbers[-1]   # Last (highest) invoice number
            
            inv_count = abs(int(to_inv.split("-")[1]) - int(from_inv.split("-")[1]))
            # Create single combined entry for all INV invoices
            inv_docs.append({
                "num": 1,
                "from": from_inv,
                "to": to_inv,
                "totnum": inv_count,
                "cancel": 0,
                "net_issue": inv_count,
            })
    
    # Combine all BOM invoices into ONE docs entry
    bom_docs = []
    if bom_invoices:
        # Sort all BOM invoices by number
        sorted_bom = sorted(bom_invoices, key=lambda x: x[1])
        
        # Get all invoice numbers for range calculation
        bom_numbers = [item[0] for item in sorted_bom]
        
        if bom_numbers:
            # Use actual invoice numbers for from/to (lowest and highest)
            from_bom = bom_numbers[0]  # First (lowest) invoice number
            to_bom = bom_numbers[-1]   # Last (highest) invoice number
            
            # Create single combined entry for all BOM invoices
            bom_docs.append({
                "num": len(inv_docs) + 1,
                "from": from_bom,
                "to": to_bom,
                "totnum": len(bom_numbers),
                "cancel": 0,
                "net_issue": len(bom_numbers),
            })
    
    # Combine INV and BOM into one doc_det entry
    all_docs = inv_docs + bom_docs
    if all_docs:
        doc_det.append({
            "doc_num": doc_num_counter,
            "doc_typ": "Invoices for outward supply",
            "docs": all_docs,
        })
        doc_num_counter += 1
    
    # Process Credit Notes separately (if any)
    if crn_invoices:
        crn_docs = []
        # Group credit notes by prefix and create ranges
        crn_buckets: dict[str, List[Tuple[int, Dict[str, Any]]]] = defaultdict(list)
        for doc_number, num, invoice in crn_invoices:
            match = INVOICE_PATTERN.match(doc_number)
            if match:
                prefix = match.group(1).upper()
            else:
                prefix = "CN"
            crn_buckets[prefix].append((num, invoice))
        
        for prefix, items in crn_buckets.items():
            sorted_items = sorted(items, key=lambda x: x[0])
            for _, group in itertools.groupby(
                enumerate(sorted_items), lambda kv: kv[0] - kv[1][0]
            ):
                group_list = list(group)
                seq = [str(item[1][0]).zfill(3) for item in group_list]
                crn_docs.append({
                    "num": len(crn_docs) + 1,
                    "from": f"{prefix}-{seq[0]}",
                    "to": f"{prefix}-{seq[-1]}",
                    "totnum": len(seq),
                    "cancel": 0,
                    "net_issue": len(seq),
                })
        
        if crn_docs:
            doc_det.append({
                "doc_num": doc_num_counter,
                "doc_typ": "Credit Note",
                "docs": crn_docs,
            })
    
    logger.info(f"doc_ranges_amazon() generated {len(doc_det)} doc_det entries")
    return doc_det

