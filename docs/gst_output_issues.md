# GST Output Issues and Fixes

## Summary of Discrepancies

Based on comparing the current implementation with the expected output (`gstr1_amazon_oct.json`) and schema (`gst_schema.json`), here are the key issues:

## Issue 1: Period Format (fp)

**Current Implementation:**
```python
fp = period or datetime.utcnow().strftime("%Y-%m")
```
- When period is provided: Uses `MMYYYY` format (e.g., `"112025"`)
- When defaulting: Uses `YYYY-MM` format (e.g., `"2025-11"`)

**Expected Format:**
- `fp` should always be `"YYYY-MM"` format (e.g., `"2025-10"`)

**Fix Required:**
- Convert `MMYYYY` period to `YYYY-MM` format
- Example: `"112025"` → `"2025-11"`

## Issue 2: Supeco Structure

**Current Implementation:**
```python
supeco = {
    "clttx": [{
        "etin": etin or DEFAULT_ETIN,  # ❌ Wrong field name
        "suppval": round2(supeco_totals["suppval"]),
        "igst": round2(supeco_totals["igst"]),
        "cgst": round2(supeco_totals["cgst"]),
        "sgst": round2(supeco_totals["sgst"]),
        # ❌ Missing: taxval, cess, flag
    }]
}
```

**Expected Structure:**
```json
{
  "clttx": [{
    "supgstin": "27ABCDE1234F1Z5",  // ✅ Should be supgstin, not etin
    "suppval": 3680,
    "taxval": 3140,                  // ❌ Missing
    "igst": 360,
    "cgst": 90,
    "sgst": 90,
    "cess": 0,                       // ❌ Missing
    "flag": "Y"                      // ❌ Missing (from schema)
  }]
}
```

**Fix Required:**
1. Change `etin` to `supgstin` (should be the supplier GSTIN, not ETIN)
2. Add `taxval` calculation: `taxval = suppval - (igst + cgst + sgst)`
3. Add `cess` field (currently 0, but should be included)
4. Add `flag` field (from schema, likely "Y" or "N")

## Issue 3: Version String

**Current:** `"PYGST-1.0"`  
**Expected:** `"GSTFLOW-AUTOMATOR-1.0.0"`

## Issue 4: B2CS Structure

**Current:** Includes `sply_ty` field in each b2cs entry  
**Expected:** Schema doesn't require `sply_ty`, but it may be acceptable. The fixture doesn't show it, but schema allows additional properties.

**Note:** This may not be an issue if the consuming system accepts it.

## Issue 5: Tax Value Calculation

**Current Logic:**
- `suppval` = sum of `abs(principal_amount_basis)` for all invoices
- `igst` = sum of `tcs_igst_amount`
- `cgst` = sum of `tcs_cgst_amount`
- `sgst` = sum of `tcs_sgst_amount`

**Expected:**
- `taxval` = `suppval - (igst + cgst + sgst)`
- This represents the taxable base amount before taxes

**Analysis:**
Looking at the expected output:
- `suppval`: 3680
- `taxval`: 3140
- `igst`: 360
- `cgst`: 90
- `sgst`: 90
- Check: 3140 + 360 + 90 + 90 = 3680 ✓

So: `taxval = suppval - (igst + cgst + sgst)`

## Issue 6: Supegstin vs ETIN

**Current:** Uses `etin` (E-commerce Tax Identification Number)  
**Expected:** Uses `supgstin` (Supplier GSTIN)

**Analysis:**
- ETIN is for e-commerce operators (like Amazon)
- Supplier GSTIN is the actual seller's GSTIN
- The `seller_gstin` from the input should be used as `supgstin`

## Issue 7: Period Conversion Logic

**Current:**
```python
def _coerce_period(period: Optional[str]) -> str:
    if period:
        if len(period) != 6 or not period.isdigit():
            raise HTTPException(status_code=400, detail="period must be MMYYYY.")
        return period  # Returns MMYYYY format
    return _default_period()  # Returns MMYYYY format
```

But in `generate_gstr1`:
```python
fp = period or datetime.utcnow().strftime("%Y-%m")  # Inconsistent!
```

**Fix:** Need to convert `MMYYYY` to `YYYY-MM` format consistently.

## Recommended Fixes

### Fix 1: Period Format Conversion
```python
def _format_period_for_fp(period: str) -> str:
    """Convert MMYYYY to YYYY-MM format."""
    if len(period) == 6 and period.isdigit():
        month = period[:2]
        year = period[2:]
        return f"{year}-{month}"
    return period  # Assume already in YYYY-MM format
```

### Fix 2: Supeco Structure
```python
# Calculate taxval
taxval = supeco_totals["suppval"] - (
    supeco_totals["igst"] + 
    supeco_totals["cgst"] + 
    supeco_totals["sgst"]
)

supeco = {
    "clttx": [{
        "supgstin": seller_gstin,  # Use seller GSTIN, not ETIN
        "suppval": round2(supeco_totals["suppval"]),
        "taxval": round2(taxval),
        "igst": round2(supeco_totals["igst"]),
        "cgst": round2(supeco_totals["cgst"]),
        "sgst": round2(supeco_totals["sgst"]),
        "cess": 0.0,  # Add cess field
        "flag": "Y"   # Add flag field (may need logic to determine Y/N)
    }]
}
```

### Fix 3: Version String
```python
"version": "GSTFLOW-AUTOMATOR-1.0.0"
```

### Fix 4: Period in generate_gstr1
```python
def generate_gstr1(...):
    # Convert period from MMYYYY to YYYY-MM
    if period and len(period) == 6 and period.isdigit():
        month = period[:2]
        year = period[2:]
        fp = f"{year}-{month}"
    else:
        fp = period or datetime.utcnow().strftime("%Y-%m")
```

## Testing Checklist

After fixes, verify:
- [ ] `fp` is in `YYYY-MM` format
- [ ] `supeco.clttx[0]` has `supgstin` (not `etin`)
- [ ] `supeco.clttx[0]` has `taxval` field
- [ ] `supeco.clttx[0]` has `cess` field
- [ ] `supeco.clttx[0]` has `flag` field
- [ ] `taxval = suppval - (igst + cgst + sgst)` is correct
- [ ] `version` is `"GSTFLOW-AUTOMATOR-1.0.0"`
- [ ] Output matches schema validation



