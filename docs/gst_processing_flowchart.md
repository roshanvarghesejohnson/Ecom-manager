# GST Processing Flowchart

## Current Implementation Flow

```mermaid
flowchart TD
    Start([User uploads CSV/XLSX file]) --> API[POST /api/gst/amazon]
    
    API --> NormalizeFile[_normalize_file<br/>Extract file from request]
    NormalizeFile --> CoercePeriod[_coerce_period<br/>Validate/Default period MMYYYY]
    
    CoercePeriod --> ReadFile[_read_file_directly<br/>Read CSV/XLSX with pandas<br/>Preserve original column names]
    ReadFile --> MapRows[map_amazon_rows<br/>Transform to normalized format]
    
    MapRows --> ValidateRow{Row has<br/>essential fields?}
    ValidateRow -->|No| SkipRow[Log warning<br/>Skip row]
    ValidateRow -->|Yes| ExtractFields[Extract fields:<br/>- invoice_number<br/>- invoice_date<br/>- ship_to_state<br/>- principal_amount_basis<br/>- igst_tax, cgst_tax, sgst_tax<br/>- igst_rate, cgst_rate, sgst_rate<br/>- shipment_type<br/>- tcs_igst_amount, tcs_cgst_amount, tcs_sgst_amount]
    
    SkipRow --> NextRow{More rows?}
    ExtractFields --> NextRow
    NextRow -->|Yes| ValidateRow
    NextRow -->|No| CheckValid{Any valid<br/>invoices?}
    
    CheckValid -->|No| Error[Raise ValueError]
    CheckValid -->|Yes| GenerateGSTR[generate_gstr1<br/>Generate GSTR-1 JSON]
    
    GenerateGSTR --> InitVars[Initialize:<br/>- seller_state from GSTIN<br/>- fp = period or current date<br/>- b2cs_map = {}<br/>- supeco_totals = {}<br/>- doc_numbers = []]
    
    InitVars --> ProcessInvoice[For each invoice row]
    
    ProcessInvoice --> AddDocNum[Add invoice_number<br/>to doc_numbers]
    AddDocNum --> DeterminePOS[_determine_pos<br/>Map state name to POS code]
    DeterminePOS --> DetermineSupplyType{pos ==<br/>seller_state?}
    
    DetermineSupplyType -->|Yes| SetIntra[sply_ty = 'INTRA']
    DetermineSupplyType -->|No| SetInter[sply_ty = 'INTER']
    
    SetIntra --> CalcRate[Calculate rate:<br/>rate = igst_rate if > 0<br/>else cgst_rate + sgst_rate]
    SetInter --> CalcRate
    
    CalcRate --> CreateKey[Create bucket key:<br/>key = sply_ty, rate, pos]
    CreateKey --> CheckShipmentType{shipment_type<br/>starts with 'ship'?}
    
    CheckShipmentType -->|Yes| SignPos[sign = +1]
    CheckShipmentType -->|No| SignNeg[sign = -1]
    
    SignPos --> UpdateB2CS[Update b2cs_map bucket:<br/>txval += principal_amount_basis * sign]
    SignNeg --> UpdateB2CS
    
    UpdateB2CS --> UpdateTax{sply_ty ==<br/>'INTER'?}
    UpdateTax -->|Yes| AddIGST[iamt += igst_tax * sign]
    UpdateTax -->|No| AddCGSTSGST[camt += cgst_tax * sign<br/>samt += sgst_tax * sign]
    
    AddIGST --> UpdateSupeco[Update supeco_totals:<br/>suppval += abs principal_amount_basis<br/>igst += tcs_igst_amount<br/>cgst += tcs_cgst_amount<br/>sgst += tcs_sgst_amount]
    AddCGSTSGST --> UpdateSupeco
    
    UpdateSupeco --> MoreInvoices{More<br/>invoices?}
    MoreInvoices -->|Yes| ProcessInvoice
    MoreInvoices -->|No| BuildB2CS[Build b2cs array:<br/>For each bucket in b2cs_map<br/>where txval > 0:<br/>- sply_ty, pos, rt<br/>- txval, iamt, camt, samt<br/>- csamt = 0.0]
    
    BuildB2CS --> BuildSupeco[Build supeco object:<br/>clttx = [{<br/>  etin: etin or DEFAULT_ETIN<br/>  suppval: round supeco_totals.suppval<br/>  igst: round supeco_totals.igst<br/>  cgst: round supeco_totals.cgst<br/>  sgst: round supeco_totals.sgst<br/>}]
    
    BuildSupeco --> BuildDocIssue[_doc_ranges<br/>Group invoice numbers<br/>into ranges]
    
    BuildDocIssue --> ParseInvoiceNum[For each invoice_number:<br/>Match pattern: IN-XXX or CN-XXX]
    ParseInvoiceNum --> GroupByPrefix[Group by prefix IN/CN]
    GroupByPrefix --> FindRanges[Find consecutive ranges<br/>in each group]
    FindRanges --> BuildDocDet[Build doc_det array:<br/>doc_typ: INV or CRN<br/>from, to, totnum, cancel, net_issue]
    
    BuildDocDet --> BuildResult[Build final result:<br/>{<br/>  gstin: seller_gstin<br/>  fp: fp<br/>  version: 'PYGST-1.0'<br/>  hash: 'TODO-HASH'<br/>  b2cs: b2cs<br/>  supeco: supeco<br/>  doc_issue: doc_issue<br/>}]
    
    BuildResult --> CleanNaN[_clean_nan_values<br/>Replace NaN/NaT/inf with None]
    CleanNaN --> SaveDB[Save to database:<br/>- Upload record<br/>- Job record<br/>- Audit log<br/>- Processed payload]
    
    SaveDB --> ReturnResponse[Return GSTResponse:<br/>{<br/>  status: 'ok'<br/>  file: filename<br/>  json: gstr<br/>  fileId: file_id<br/>}]
    
    ReturnResponse --> End([End])
    Error --> End
    
    style Start fill:#e1f5ff
    style End fill:#ffe1f5
    style Error fill:#ffcccc
    style ValidateRow fill:#fff4e1
    style DetermineSupplyType fill:#fff4e1
    style CheckShipmentType fill:#fff4e1
    style UpdateTax fill:#fff4e1
    style MoreInvoices fill:#fff4e1
    style NextRow fill:#fff4e1
```

## Issues Identified

### 1. **Period Format Mismatch**
- **Current**: `fp = period or datetime.utcnow().strftime("%Y-%m")` but period is in `MMYYYY` format
- **Expected**: `fp` should be `"YYYY-MM"` format (e.g., `"2025-10"`)
- **Location**: `gstr.py:66`
- **Issue**: When period is provided as `"112025"`, it's used directly. When defaulting, it uses `"%Y-%m"` format, causing inconsistency.

### 2. **Supeco Structure Mismatch**
- **Current**: Uses `etin` field
  ```python
  {
    "etin": etin or DEFAULT_ETIN,
    "suppval": ...,
    "igst": ...,
    "cgst": ...,
    "sgst": ...
  }
  ```
- **Expected** (from schema and fixture): Should use `supgstin`, `taxval`, `cess`, and `flag`
  ```json
  {
    "supgstin": "27ABCDE1234F1Z5",
    "suppval": 3680,
    "taxval": 3140,
    "igst": 360,
    "cgst": 90,
    "sgst": 90,
    "cess": 0,
    "flag": "Y"  // or "N"
  }
  ```
- **Location**: `gstr.py:112-122`
- **Missing Fields**: `taxval`, `cess`, `flag`

### 3. **Version String**
- **Current**: `"PYGST-1.0"`
- **Expected**: `"GSTFLOW-AUTOMATOR-1.0.0"`
- **Location**: `gstr.py:129`

### 4. **B2CS Structure**
- **Current**: Includes `sply_ty` field
- **Expected**: May not need `sply_ty` (check schema - schema doesn't require it, but fixture doesn't show it)
- **Note**: Schema doesn't require `sply_ty`, but current implementation includes it. This might be acceptable.

### 5. **Tax Calculation Logic**
- **Current**: 
  - For INTER: `iamt += igst_tax * sign`
  - For INTRA: `camt += cgst_tax * sign`, `samt += sgst_tax * sign`
- **Potential Issue**: Need to verify if the tax amounts from input are already calculated correctly or need recalculation based on `txval * rate`.

### 6. **Supeco Tax Values**
- **Current**: Uses `tcs_igst_amount`, `tcs_cgst_amount`, `tcs_sgst_amount` directly
- **Expected**: May need to calculate `taxval` separately (taxable value before TCS)
- **Missing**: `taxval` calculation - currently only tracking `suppval` (supply value)

### 7. **Rate Calculation**
- **Current**: `rate = igst_rate if igst_rate > 0 else cgst_rate + sgst_rate`
- **Potential Issue**: For INTRA supplies, should use `cgst_rate` or `sgst_rate` individually, not sum. The sum might be correct if both rates are the same (e.g., 2.5% + 2.5% = 5%), but this should be verified.

## Data Flow Summary

1. **Input**: CSV/XLSX file with Amazon-specific columns
2. **Mapping**: Raw rows → Normalized invoice objects
3. **Aggregation**: Invoices → B2CS buckets (grouped by supply_type, rate, POS)
4. **Tax Calculation**: Per invoice → Accumulate to buckets
5. **TCS Aggregation**: Per invoice → Total TCS amounts
6. **Document Ranges**: Invoice numbers → Grouped ranges
7. **Output**: GSTR-1 JSON structure

## Key Transformations

| Stage | Input | Output |
|-------|-------|--------|
| File Reading | CSV/XLSX bytes | List of dicts (original column names) |
| Mapping | Raw row dict | Normalized invoice dict |
| B2CS Aggregation | List of invoices | Dict keyed by (sply_ty, rate, pos) |
| Supeco Aggregation | List of invoices | Totals dict |
| Document Ranges | List of invoice numbers | List of range objects |



