# Flipkart Module Implementation Summary

## Overview

A completely isolated Flipkart module has been created for GSTR-1 generation. This module is **completely separate** from Amazon logic and implements Flipkart-specific GST rules.

## Files Created

### 1. Core Flipkart Module
- **`app/services/flipkart/__init__.py`** - Module initialization
- **`app/services/flipkart/parser.py`** - Flipkart Tax Report Excel parser
- **`app/services/flipkart/gstr_generator.py`** - Flipkart-specific GSTR-1 generator
- **`app/services/flipkart/exporter.py`** - Flipkart Excel exporter

### 2. Sample Data
- **`sample_data/flipkart_min.csv`** - Updated with actual Flipkart data structure

### 3. Utility Scripts
- **`scripts/extract_flipkart_from_excel.py`** - Extract data from Excel "Cash Back Report" sheet

## Files Modified

### 1. `app/api/gst.py`
- Updated imports to use new Flipkart module
- Modified single-file processing to use `parse_flipkart_tax_report()` and `generate_flipkart_gstr1()`
- Modified multi-file processing to use Flipkart module
- Updated Excel export to use Flipkart exporter for Flipkart files
- **Amazon logic remains completely unchanged**

## Flipkart-Specific Logic

### 1. Input Processing
- **Parser**: `parse_flipkart_tax_report()`
  - Reads "Cash Back Report" sheet from Excel (falls back to first sheet)
  - Handles Flipkart column names:
    - Seller GSTIN
    - Event Type (Sale / Return / Cancellation)
    - Buyer Invoice ID
    - Buyer Invoice Date
    - Customer Delivery State
    - Taxable Value
    - IGST/CGST/SGST Amounts
  - **Sale vs Return Handling**:
    - Sales → positive values
    - Returns → negative values
    - Cancellations → skipped (ignored)

### 2. Supply Classification
- **All supplies are B2CS (OE)**
  - All customers are unregistered
  - All sales through E-commerce Operator
  - All invoices below ₹2.5L
  - No B2B, B2CL, or export logic

### 3. Place of Supply Logic
- **Place of Supply = Customer Delivery State**
- Seller GSTIN state = Seller's home state
- If POS = Seller State → INTRA → CGST + SGST
- If POS ≠ Seller State → INTER → IGST

### 4. Aggregation Logic
- **State-wise aggregation**
- **GST-rate-wise aggregation**
- **Supply-type-wise aggregation** (INTRA/INTER)
- Returns are **netted** into state-wise totals (negative values aggregated with positive)
- Invoice-level detail not required in B2CS

### 5. GSTR-1 Output Structure

#### A. B2CS (OE) Table
- For each state:
  - Supply Type (INTRA / INTER)
  - Place of Supply (State Code)
  - GST Rate
  - Net Taxable Value (after netting sales - returns)
  - IGST or CGST + SGST
  - ECO flag = "OE"
- Only positive net values included (after aggregation)

#### B. Summary for Supplies through ECO (Table 14)
- Nature of Supply: "Liable to collect tax u/s 52 (TCS)"
- GSTIN of E-commerce Operator: Flipkart GSTIN (fixed: `29AABCU9603R1ZX`)
- Net value of supplies: Net taxable value (sales − returns)
- Integrated tax: Net IGST
- Central tax: Net CGST
- State/UT tax: Net SGST
- Cess: 0
- **Numerically reconciles with B2CS**

#### C. Document Issue Summary
- Outward invoices (INV)
- Credit notes (CRN)
- Includes:
  - From serial number
  - To serial number
  - Total count
  - Cancelled count
  - Net issued

## Key Features

### ✅ Complete Isolation
- No shared code with Amazon
- No dependencies on Amazon logic
- Self-contained module

### ✅ Flipkart-Specific Rules
- Event Type handling (Sale/Return/Cancellation)
- Negative value netting
- ECO reporting with Flipkart GSTIN
- Place of Supply = Delivery State

### ✅ Output Formats
- **GSTR-1 JSON**: GST-portal compliant
- **GSTR-1 Excel**: Human-readable with separate sheets:
  - B2CS
  - ECO_Summary
  - Doc_Issue
  - RawInputs (optional)
  - Normalized (optional)
  - Summary

## API Integration

### Single File Upload
```python
# Flipkart file processing
records = parse_flipkart_tax_report(upload)
gstr = generate_flipkart_gstr1(records, seller_gstin, period)
```

### Multi-File Upload
- Files grouped by platform
- Flipkart files processed separately
- Results merged if same GSTIN, separated if different

### Excel Export
- Automatically detects platform from database
- Uses `build_flipkart_excel_bytes()` for Flipkart files
- Uses standard exporter for Amazon files

## Configuration

### Flipkart GSTIN
Located in: `app/services/flipkart/gstr_generator.py`
```python
FLIPKART_GSTIN = "29AABCU9603R1ZX"  # Update if needed
```

## Testing

The module is ready for testing with:
- Flipkart Tax Report Excel files
- "Cash Back Report" sheet
- Sample data in `sample_data/flipkart_min.csv`

## Backward Compatibility

✅ **100% Maintained**
- Amazon processing unchanged
- Existing APIs work as before
- No breaking changes

## Next Steps

1. Test with actual Flipkart Tax Report Excel files
2. Verify GSTR-1 output matches GST tools used by Flipkart sellers
3. Update Flipkart GSTIN if needed
4. Adjust column mappings if Flipkart file format differs

## Module Structure

```
app/services/flipkart/
├── __init__.py          # Module initialization
├── parser.py            # Excel parser (Tax Report)
├── gstr_generator.py    # GSTR-1 generator (Flipkart logic)
└── exporter.py          # Excel exporter (Flipkart format)
```

## Key Differences from Amazon

| Aspect | Amazon | Flipkart |
|--------|--------|----------|
| Parser | Raw file reader | Tax Report Excel parser |
| Event Types | Shipment/Credit Note | Sale/Return/Cancellation |
| Returns | Separate credit notes | Negative values, netted |
| Place of Supply | Ship To State | Customer Delivery State |
| Supply Type | B2B/B2CL/B2CS | B2CS (OE) only |
| ECO Summary | ETIN-based | Flipkart GSTIN-based |
| Document Issue | Platform-specific | Standard ranges |

## Notes

- The module is **completely isolated** - no Amazon code is used
- All Flipkart logic is self-contained
- Future platforms can be added without affecting Flipkart
- The module follows the exact requirements specified

