"""GST API routes."""
from __future__ import annotations

import json
import logging
from collections import defaultdict
from datetime import datetime
import uuid
from typing import Annotated, Any, Dict, List, Optional

import numpy as np
import pandas as pd
from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Request,
    Response,
    UploadFile,
    status,
)
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import crud, models
from app.db.session import get_db
from app.services import exporter
from app.services.amazon.parser import doc_ranges_amazon
from app.services.flipkart.parser import parse_flipkart_tax_report
from app.services.flipkart.gstr_generator import generate_flipkart_gstr1
from app.services.flipkart.exporter import build_flipkart_excel_bytes
from app.services.gstr import generate_gstr1
from app.services.mapper_amazon import map_amazon_rows

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/gst", tags=["gst"])

# Helper functions for merging GSTR results
def round2(value: float) -> float:
    """Round to 2 decimal places."""
    return float(f"{value:.2f}")

DEFAULT_ETIN = "27AAICA3918J1CT"


class GSTResponse(BaseModel):
    status: str = "ok"
    file: str
    json: dict
    fileId: str


class MultiFileResult(BaseModel):
    fileName: str
    platform: str
    status: str  # "success" or "error"
    gst_json: dict | None = None
    fileId: str | None = None
    error: str | None = None


class MultiFileResponse(BaseModel):
    status: str  # "success" or "partial_success"
    results: list[MultiFileResult]


def _default_period() -> str:
    result = datetime.utcnow().strftime("%m%Y")
    logger.info(f"_default_period() called - output: {result}")
    return result


def _coerce_period(period: Optional[str]) -> str:
    logger.info(f"_coerce_period() called - input: period={period}")
    if period:
        if len(period) != 6 or not period.isdigit():
            raise HTTPException(status_code=400, detail="period must be MMYYYY.")
        logger.info(f"_coerce_period() output: {period}")
        return period
    result = _default_period()
    logger.info(f"_coerce_period() output (default): {result}")
    return result


def _normalize_file(file: UploadFile | None, alt: UploadFile | None) -> UploadFile:
    logger.info(f"_normalize_file() called - input: file={file.filename if file else None}, alt={alt.filename if alt else None}")
    upload = file or alt
    if upload is None:
        raise HTTPException(status_code=400, detail="Upload field 'file' or platform key is required.")
    logger.info(f"_normalize_file() output: filename={upload.filename}")
    return upload


def _detect_platform_from_file(upload: UploadFile) -> str:
    """Auto-detect platform from file headers. Returns 'amazon' or 'flipkart'."""
    try:
        raw = upload.file.read()
        upload.file.seek(0)
        buffer = pd.io.common.BytesIO(raw)
        
        if upload.filename and upload.filename.lower().endswith(".xlsx"):
            df = pd.read_excel(buffer, nrows=1)
        else:
            df = pd.read_csv(buffer, nrows=1)
        
        columns = [col.lower().strip() for col in df.columns]
        
        # Check for Flipkart-specific columns
        flipkart_indicators = ['order id', 'orderid', 'settlement id', 'settlementid']
        if any(indicator in ' '.join(columns) for indicator in flipkart_indicators):
            return "flipkart"
        
        # Default to amazon
        return "amazon"
    except Exception as exc:
        logger.warning(f"Failed to auto-detect platform for {upload.filename}: {exc}")
        return "amazon"


def _merge_gstr_results(gstr_list: list[dict[str, Any]], gstin: str, period: str, etin: str | None) -> dict[str, Any]:
    """Merge multiple GSTR-1 results into one. All must have same GSTIN."""
    if not gstr_list:
        raise ValueError("Cannot merge empty GSTR-1 results list")
    
    if len(gstr_list) == 1:
        return gstr_list[0]
    
    logger.info(f"Merging {len(gstr_list)} GSTR-1 results for GSTIN {gstin}")
    
    # Initialize merged result with first GSTR
    merged = gstr_list[0].copy()
    
    # Merge b2cs: combine all b2cs entries, grouping by key
    b2cs_map: dict[tuple[str, float, str], dict[str, float]] = {}
    for gstr in gstr_list:
        for b2c in gstr.get("b2cs", []):
            key = (b2c.get("sply_ty", ""), b2c.get("rt", 0.0), b2c.get("pos", ""))
            if key not in b2cs_map:
                b2cs_map[key] = {
                    "txval": 0.0,
                    "iamt": 0.0,
                    "camt": 0.0,
                    "samt": 0.0,
                    "csamt": 0.0,
                }
            bucket = b2cs_map[key]
            bucket["txval"] += float(b2c.get("txval", 0.0))
            bucket["iamt"] += float(b2c.get("iamt", 0.0))
            bucket["camt"] += float(b2c.get("camt", 0.0))
            bucket["samt"] += float(b2c.get("samt", 0.0))
            bucket["csamt"] += float(b2c.get("csamt", 0.0))
    
    # Convert back to b2cs list
    merged_b2cs = []
    for key, values in b2cs_map.items():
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
                "csamt": round2(values["csamt"])
            })
        else:
            data.update({
                "camt": round2(values["camt"]),
                "samt": round2(values["samt"]),
                "csamt": round2(values["csamt"])
            })
        merged_b2cs.append(data)
    
    merged["b2cs"] = merged_b2cs
    
    # Merge supeco: sum all totals
    merged_supeco = {
        "clttx": [{
            "etin": etin or DEFAULT_ETIN,
            "suppval": 0.0,
            "igst": 0.0,
            "cgst": 0.0,
            "sgst": 0.0,
        }]
    }
    for gstr in gstr_list:
        supeco = gstr.get("supeco", {})
        clttx = supeco.get("clttx", [])
        if clttx:
            merged_supeco["clttx"][0]["suppval"] += float(clttx[0].get("suppval", 0.0))
            merged_supeco["clttx"][0]["igst"] += float(clttx[0].get("igst", 0.0))
            merged_supeco["clttx"][0]["cgst"] += float(clttx[0].get("cgst", 0.0))
            merged_supeco["clttx"][0]["sgst"] += float(clttx[0].get("sgst", 0.0))
    
    # Round supeco values
    merged_supeco["clttx"][0]["suppval"] = round2(merged_supeco["clttx"][0]["suppval"])
    merged_supeco["clttx"][0]["igst"] = round2(merged_supeco["clttx"][0]["igst"])
    merged_supeco["clttx"][0]["cgst"] = round2(merged_supeco["clttx"][0]["cgst"])
    merged_supeco["clttx"][0]["sgst"] = round2(merged_supeco["clttx"][0]["sgst"])
    
    merged["supeco"] = merged_supeco
    
    # Merge doc_issue: combine all doc_det entries
    merged_doc_det = []
    for gstr in gstr_list:
        doc_issue = gstr.get("doc_issue", {})
        doc_det = doc_issue.get("doc_det", [])
        merged_doc_det.extend(doc_det)
    
    merged["doc_issue"] = {"doc_det": merged_doc_det}
    
    # Ensure GSTIN and period are set
    merged["gstin"] = gstin
    merged["fp"] = period
    
    logger.info(f"Merged GSTR-1: b2cs_count={len(merged_b2cs)}, doc_det_count={len(merged_doc_det)}")
    return merged


def _validate_file(upload: UploadFile) -> None:
    """Validate file size and type."""
    MAX_SIZE = 10 * 1024 * 1024  # 10MB
    
    # Validate file type first
    if not upload.filename:
        raise HTTPException(status_code=400, detail="File must have a filename.")
    
    ext = upload.filename.lower().split('.')[-1]
    if ext not in ['csv', 'xlsx', 'xls']:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}. Only CSV and XLSX are supported."
        )
    
    # Check file size if available (FastAPI UploadFile may not always have size)
    # We'll do a more thorough check during actual file reading
    if upload.size and upload.size > MAX_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File {upload.filename} exceeds 10MB size limit."
        )


def _clean_nan_values(data: Any) -> Any:
    """Recursively clean NaN, NaT, and inf values from data structures for JSON serialization."""
    if isinstance(data, dict):
        return {k: _clean_nan_values(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [_clean_nan_values(item) for item in data]
    elif isinstance(data, (float, np.floating)):
        if np.isnan(data) or np.isinf(data):
            return None
        return float(data)
    elif isinstance(data, (int, np.integer)):
        return int(data)
    elif pd.isna(data):
        return None
    else:
        return data


def _read_file_directly(upload: UploadFile) -> list[dict[str, Any]]:
    """Read CSV/XLSX file directly without normalization, assuming correct format."""
    logger.info(f"_read_file_directly() called - input: filename={upload.filename}")
    raw = upload.file.read()
    upload.file.seek(0)
    buffer = pd.io.common.BytesIO(raw)
    
    try:
        if upload.filename and upload.filename.lower().endswith(".xlsx"):
            df = pd.read_excel(buffer)
            logger.info(f"Read Excel file - rows={len(df)}, columns={len(df.columns)}")
        else:
            df = pd.read_csv(buffer)
            logger.info(f"Read CSV file - rows={len(df)}, columns={len(df.columns)}")
    except Exception as exc:
        logger.error(f"Failed to read file: {exc}")
        raise HTTPException(status_code=400, detail=f"Failed to read file: {exc}") from exc
    
    df = df.dropna(how="all")
    if df.empty:
        logger.error("Uploaded file is empty")
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    
    # Convert to list of dictionaries with original column names
    records = df.to_dict("records")
    # Clean NaN values for JSON serialization
    records = _clean_nan_values(records)
    logger.info(f"_read_file_directly() output: records_count={len(records)}, sample_keys={list(records[0].keys())[:5] if records else []}")
    return records


@router.post("/amazon")
async def process_amazon(
    file: Annotated[UploadFile | None, File()] = None,
    amazon: Annotated[UploadFile | None, File()] = None,
    files: Annotated[List[UploadFile], File()] = [],
    period: Annotated[Optional[str], Form()] = None,
    etin: Annotated[Optional[str], Form()] = None,
    platforms: Annotated[str | None, Form()] = None,
    db: Session = Depends(get_db),
) -> GSTResponse | MultiFileResponse:
    logger.info(f"process_amazon() called - input: file={file.filename if file else None}, amazon={amazon.filename if amazon else None}, files_count={len(files)}, period={period}, etin={etin}")
    safe_period = _coerce_period(period)

    # Collect all files
    all_files: list[UploadFile] = []
    if files:
        all_files.extend(files)
    if file:
        all_files.append(file)
    if amazon:
        all_files.append(amazon)
    
    if not all_files:
        raise HTTPException(status_code=400, detail="Upload field 'file' or 'amazon' is required.")

    # Single file processing (backward compatibility)
    if len(all_files) == 1:
        upload = all_files[0]
        return await _process_single_file(upload, "amazon", safe_period, etin, db)

    # Multiple file processing
    # Parse platform mapping if provided
    platform_map: dict[str, str] = {}
    if platforms:
        try:
            platform_map = json.loads(platforms)
            if not isinstance(platform_map, dict):
                raise ValueError("platforms must be a JSON object")
        except (json.JSONDecodeError, ValueError) as exc:
            logger.warning(f"Failed to parse platforms JSON: {exc}, using amazon for all")
    
    results: list[MultiFileResult] = []
    success_count = 0
    
    for upload in all_files:
        try:
            # For /amazon endpoint, default to amazon platform
            file_platform = platform_map.get(upload.filename, "amazon")
            result = await _process_single_file(upload, file_platform, safe_period, etin, db)
            results.append(MultiFileResult(
                fileName=upload.filename or "unknown",
                platform="amazon",
                status="success",
                gst_json=result.json,
                fileId=result.fileId,
            ))
            success_count += 1
        except Exception as exc:
            error_msg = str(exc)
            logger.error(f"Failed to process file {upload.filename}: {error_msg}")
            results.append(MultiFileResult(
                fileName=upload.filename or "unknown",
                platform="amazon",
                status="error",
                error=error_msg,
            ))
    
    response_status = "success" if success_count == len(all_files) else "partial_success"
    return MultiFileResponse(status=response_status, results=results)


async def _process_single_file(
    upload: UploadFile,
    platform: str,
    period: str,
    etin: str | None,
    db: Session,
) -> GSTResponse:
    """Process a single file and return GSTResponse."""
    _validate_file(upload)
    
    # Auto-detect platform if needed
    if platform == "auto":
        platform = _detect_platform_from_file(upload)
        logger.info(f"Auto-detected platform '{platform}' for file {upload.filename}")
    
    platform = platform.lower()
    if platform not in ["amazon", "flipkart"]:
        raise HTTPException(status_code=400, detail=f"Unsupported platform: {platform}")
    
    # Process files based on platform
    if platform == "amazon":
        # Amazon: use raw file reading (existing behavior - UNCHANGED)
        records = _read_file_directly(upload)
        logger.info(f"_read_file_directly() output: records_count={len(records)}, sample_keys={list(records[0].keys())[:5] if records else []}")
        invoices, seller = map_amazon_rows(records)
        logger.info(f"map_amazon_rows() output: invoices_count={len(invoices)}, seller={seller}")
        gstr = generate_gstr1(invoices, seller, period, etin, doc_ranges_fn=doc_ranges_amazon)
    elif platform == "flipkart":
        # Flipkart: use isolated Flipkart module
        records = parse_flipkart_tax_report(upload)
        logger.info(f"parse_flipkart_tax_report() output: records_count={len(records)}")
        
        if not records:
            raise HTTPException(status_code=400, detail="No valid records found in Flipkart file")
        
        # Extract seller GSTIN from records (should be in all records)
        seller = records[0].get("seller_gstin", "") if records else ""
        if not seller:
            raise HTTPException(status_code=400, detail="Seller GSTIN not found in Flipkart data")
        
        logger.info(f"Seller GSTIN: {seller}")
        gstr = generate_flipkart_gstr1(records, seller, period)
    else:
        raise HTTPException(status_code=400, detail="Unsupported platform.")
    logger.info(f"generate_gstr1() output: gstr_keys={list(gstr.keys())}, fp={gstr.get('fp')}, b2cs_count={len(gstr.get('b2cs', []))}")

    db_upload = crud.create_upload(
        db,
        filename=upload.filename or "upload",
        platform=platform,
        seller_gstin=seller,
        period=period,
        uploaded_by=None,
    )
    crud.create_job(db, upload_id=db_upload.id, job_type=f"gst_{platform}")
    # Determine invoice count for audit
    invoice_count = len(records) if platform == "flipkart" else len(invoices)
    crud.log_audit(
        db,
        action=f"gst_{platform}",
        payload={"upload_id": db_upload.id, "invoice_count": invoice_count},
        user=None,
    )

    file_id = uuid.uuid4().hex
    cleaned_gstr = _clean_nan_values(gstr)
    # For Flipkart: records are already normalized invoices
    # For Amazon: invoices are mapped from records
    if platform == "flipkart":
        cleaned_invoices = _clean_nan_values(records)
        cleaned_records = _clean_nan_values(records)
    else:
        cleaned_invoices = _clean_nan_values(invoices)
        cleaned_records = _clean_nan_values(records)
    crud.create_processed_payload(
        db,
        upload_id=db_upload.id,
        file_id=file_id,
        payload=cleaned_gstr,
        normalized=cleaned_invoices,
        raw=cleaned_records,
    )

    filename = f"GSTR1_from_{platform}_{gstr['fp']}.json"
    result = GSTResponse(file=filename, json=gstr, fileId=file_id)
    logger.info(f"_process_single_file() output: file={result.file}, fileId={result.fileId}, status={result.status}")
    return result


@router.post("/generate")
async def process_generic(
    platform: Annotated[str | None, Form()] = None,
    period: Annotated[Optional[str], Form()] = None,
    etin: Annotated[Optional[str], Form()] = None,
    files: Annotated[List[UploadFile], File()] = [],
    file: Annotated[UploadFile | None, File()] = None,
    platforms: Annotated[str | None, Form()] = None,
    payload: Annotated[str | None, Form()] = None,
    db: Session = Depends(get_db),
) -> GSTResponse | MultiFileResponse:
    safe_period = _coerce_period(period)
    
    # Collect all files
    all_files: list[UploadFile] = []
    if files:
        all_files.extend(files)
        logger.info(f"Added {len(files)} files from 'files' parameter")
    if file:
        all_files.append(file)
        logger.info(f"Added 1 file from 'file' parameter")
    
    # Debug logging
    logger.info(f"process_generic() called - input: platform={platform}, period={period}, etin={etin}, files_count={len(all_files)}, payload_length={len(payload) if payload else 0}")
    logging.info(f"files found are : {[f.filename if f else 'None' for f in all_files]}")
    logging.info(f"payload found are : {payload}")
    logging.info(f"platforms found are : {platforms}")
    logging.info(f"safe_period found are : {safe_period}")
    logging.info(f"etin found are : {etin}")
    
    # Handle JSON payload (existing functionality)
    if payload is not None:
        if all_files:
            raise HTTPException(status_code=400, detail="Cannot provide both file upload and JSON payload.")
        try:
            parsed = json.loads(payload or "[]")
        except json.JSONDecodeError as exc:
            raise HTTPException(status_code=400, detail=f"Invalid JSON payload: {exc}") from exc
        if not isinstance(parsed, list):
            raise HTTPException(status_code=400, detail="Payload must be a JSON array of invoices.")
        
        # Single file JSON payload processing (existing behavior)
        if platform is None:
            platform = "amazon"
        platform = platform.lower()
        records = parsed
        logger.info(f"JSON payload parsed: records_count={len(records)}")
        
        if platform == "amazon":
            # Amazon: map raw records (existing behavior - UNCHANGED)
            invoices, seller = map_amazon_rows(records)
            gstr = generate_gstr1(invoices, seller, safe_period, etin, doc_ranges_fn=doc_ranges_amazon)
        elif platform == "flipkart":
            # Flipkart: use isolated Flipkart module for JSON payload
            # Extract seller GSTIN from records
            seller = ""
            for record in records:
                if record.get("seller_gstin"):
                    seller = record["seller_gstin"]
                    break
            gstr = generate_flipkart_gstr1(records, seller, safe_period)
        else:
            raise HTTPException(status_code=400, detail="Unsupported platform.")
        
        db_upload = crud.create_upload(
            db,
            filename="payload",
            platform=platform,
            seller_gstin=seller,
            period=safe_period,
            uploaded_by=None,
        )
        crud.create_job(db, upload_id=db_upload.id, job_type=f"gst_{platform}")
        crud.log_audit(db, action=f"gst_{platform}", payload={"upload_id": db_upload.id, "invoice_count": len(invoices)}, user=None)
        
        file_id = uuid.uuid4().hex
        cleaned_gstr = _clean_nan_values(gstr)
        cleaned_invoices = _clean_nan_values(invoices)
        cleaned_records = _clean_nan_values(records)
        crud.create_processed_payload(db, upload_id=db_upload.id, file_id=file_id, payload=cleaned_gstr, normalized=cleaned_invoices, raw=cleaned_records)
        
        filename = f"GSTR1_from_{platform}_{gstr['fp']}.json"
        return GSTResponse(file=filename, json=gstr, fileId=file_id)

    # Handle file uploads
    # Normalize: if single file provided as 'file', use it; otherwise use 'files' list
    # This maintains backward compatibility
    
    if not all_files:
        raise HTTPException(status_code=400, detail="Provide a file upload or JSON payload.")

    # Parse platform mapping
    platform_map: dict[str, str] = {}
    if platforms:
        try:
            platform_map = json.loads(platforms)
            if not isinstance(platform_map, dict):
                raise ValueError("platforms must be a JSON object")
        except (json.JSONDecodeError, ValueError) as exc:
            logger.warning(f"Failed to parse platforms JSON: {exc}, using defaults")
            platform_map = {}

    # STEP 1: RECEIVE FILES SAFELY - Preserve existing single-file logic
    # Single file processing (backward compatibility - UNCHANGED)
    if len(all_files) == 1:
        upload = all_files[0]
        file_platform = platform_map.get(upload.filename, platform or "auto")
        if file_platform == "auto" and platform:
            file_platform = platform
        if not file_platform or file_platform == "auto":
            file_platform = "auto"
        return await _process_single_file(upload, file_platform, safe_period, etin, db)

    # STEP 2: GROUP FILES BY PLATFORM
    # Multiple file processing - NEW LOGIC
    
    # Determine platform for each file
    file_platforms: dict[str, str] = {}
    for upload in all_files:
        file_platform = platform_map.get(upload.filename, platform or "auto")
        if file_platform == "auto" and platform:
            file_platform = platform
        if not file_platform or file_platform == "auto":
            file_platform = _detect_platform_from_file(upload)
        file_platform = file_platform.lower()
        if file_platform not in ["amazon", "flipkart"]:
            raise HTTPException(status_code=400, detail=f"Unsupported platform for file {upload.filename}: {file_platform}")
        file_platforms[upload.filename or f"file_{len(file_platforms)}"] = file_platform
    
    # Group files by platform
    platform_groups: dict[str, list[UploadFile]] = defaultdict(list)
    for upload in all_files:
        platform_key = file_platforms[upload.filename or f"file_{all_files.index(upload)}"]
        platform_groups[platform_key].append(upload)
    
    logger.info(f"Grouped {len(all_files)} files into {len(platform_groups)} platform groups: {list(platform_groups.keys())}")
    
    # STEP 3: MERGE FILES PER PLATFORM
    # STEP 4: GENERATE GSTR-1 PER PLATFORM
    platform_results: dict[str, dict[str, Any]] = {}
    platform_gstins: dict[str, str] = {}
    platform_errors: dict[str, str] = {}
    
    for platform_key, platform_files in platform_groups.items():
        try:
            # Parse and normalize all files for this platform
            all_records: list[dict[str, Any]] = []
            all_raw_records: list[dict[str, Any]] = []
            
            # Process files based on platform
            for upload in platform_files:
                _validate_file(upload)
                
                if platform_key == "amazon":
                    # Amazon: use raw file reading (existing behavior - UNCHANGED)
                    records = _read_file_directly(upload)
                    logger.info(f"Parsed Amazon file {upload.filename}: {len(records)} records")
                elif platform_key == "flipkart":
                    # Flipkart: use isolated Flipkart module
                    records = parse_flipkart_tax_report(upload)
                    logger.info(f"Parsed Flipkart file {upload.filename}: {len(records)} records")
                else:
                    raise HTTPException(status_code=400, detail=f"Unsupported platform: {platform_key}")
                
                all_records.extend(records)
                all_raw_records.extend(records)
            
            if not all_records:
                raise HTTPException(status_code=400, detail=f"No valid records found in files for platform {platform_key}")
            
            # Map/normalize rows for this platform
            if platform_key == "amazon":
                # Amazon: map raw records (existing behavior - UNCHANGED)
                invoices, seller = map_amazon_rows(all_records)
                logger.info(f"Merged {len(platform_files)} Amazon files: {len(invoices)} total invoices, seller={seller}")
                gstr = generate_gstr1(invoices, seller, safe_period, etin, doc_ranges_fn=doc_ranges_amazon)
            elif platform_key == "flipkart":
                # Flipkart: use isolated Flipkart module
                if not all_records:
                    raise HTTPException(status_code=400, detail=f"No valid records found in Flipkart files")
                
                # Extract seller GSTIN from records (should be in all records)
                seller = all_records[0].get("seller_gstin", "") if all_records else ""
                if not seller:
                    raise HTTPException(status_code=400, detail="Seller GSTIN not found in Flipkart data")
                
                logger.info(f"Merged {len(platform_files)} Flipkart files: {len(all_records)} total records, seller={seller}")
                gstr = generate_flipkart_gstr1(all_records, seller, safe_period)
            else:
                raise HTTPException(status_code=400, detail=f"Unsupported platform: {platform_key}")
            
            platform_results[platform_key] = gstr
            platform_gstins[platform_key] = seller
            logger.info(f"Generated GSTR-1 for platform {platform_key}: GSTIN={seller}, invoices={len(invoices)}")
            
        except Exception as exc:
            error_msg = str(exc)
            logger.error(f"Failed to process platform {platform_key}: {error_msg}")
            platform_errors[platform_key] = error_msg
    
    # STEP 5: COMBINE PLATFORM RESULTS
    if not platform_results:
        # All platforms failed
        results: list[MultiFileResult] = []
        for upload in all_files:
            platform_key = file_platforms.get(upload.filename or f"file_{all_files.index(upload)}", "unknown")
            error_msg = platform_errors.get(platform_key, "Unknown error")
            results.append(MultiFileResult(
                fileName=upload.filename or "unknown",
                platform=platform_key,
                status="error",
                error=error_msg,
            ))
        return MultiFileResponse(status="partial_success", results=results)
    
    # Check if all platforms have same GSTIN
    unique_gstins = set(platform_gstins.values())
    if len(unique_gstins) == 1:
        # Same GSTIN: merge into one final GSTR JSON
        gstin = list(unique_gstins)[0]
        merged_gstr = _merge_gstr_results(list(platform_results.values()), gstin, safe_period, etin)
        
        # Create single database record for merged result
        db_upload = crud.create_upload(
            db,
            filename=f"merged_{'_'.join(platform_results.keys())}",
            platform=",".join(platform_results.keys()),
            seller_gstin=gstin,
            period=safe_period,
            uploaded_by=None,
        )
        crud.create_job(db, upload_id=db_upload.id, job_type="gst_merged")
        
        file_id = uuid.uuid4().hex
        cleaned_gstr = _clean_nan_values(merged_gstr)
        crud.create_processed_payload(
            db,
            upload_id=db_upload.id,
            file_id=file_id,
            payload=cleaned_gstr,
            normalized=None,  # Merged result, no normalized data
            raw=None,  # Merged result, no raw data
        )
        
        filename = f"GSTR1_merged_{merged_gstr['fp']}.json"
        result = GSTResponse(file=filename, json=merged_gstr, fileId=file_id)
        logger.info(f"Merged GSTR-1 result: file={result.file}, fileId={result.fileId}")
        return result
    else:
        # Different GSTINs: return array of platform-wise results
        results: list[MultiFileResult] = []
        for platform_key, gstr in platform_results.items():
            # Create database record per platform
            db_upload = crud.create_upload(
                db,
                filename=f"{platform_key}_merged",
                platform=platform_key,
                seller_gstin=platform_gstins[platform_key],
                period=safe_period,
                uploaded_by=None,
            )
            crud.create_job(db, upload_id=db_upload.id, job_type=f"gst_{platform_key}")
            
            file_id = uuid.uuid4().hex
            cleaned_gstr = _clean_nan_values(gstr)
            crud.create_processed_payload(
                db,
                upload_id=db_upload.id,
                file_id=file_id,
                payload=cleaned_gstr,
                normalized=None,
                raw=None,
            )
            
            results.append(MultiFileResult(
                fileName=f"{platform_key}_merged",
                platform=platform_key,
                status="success",
                gst_json=gstr,
                fileId=file_id,
            ))
        
        # Add error results
        for platform_key, error_msg in platform_errors.items():
            results.append(MultiFileResult(
                fileName=f"{platform_key}_files",
                platform=platform_key,
                status="error",
                error=error_msg,
            ))
        
        response_status = "success" if not platform_errors else "partial_success"
        return MultiFileResponse(status=response_status, results=results)


@router.get("/export/json")
async def export_json(fileId: str, db: Session = Depends(get_db)) -> dict:
    logger.info(f"export_json() called - input: fileId={fileId}")
    record = crud.get_processed_payload(db, file_id=fileId)
    if not record:
        raise HTTPException(status_code=404, detail="fileId not found")
    result = record.payload_json
    logger.info(f"export_json() output: payload_keys={list(result.keys()) if isinstance(result, dict) else 'not_dict'}, upload_id={record.upload_id}")
    return result


@router.get("/export/xlsx")
async def export_xlsx(fileId: str, db: Session = Depends(get_db)) -> Response:
    logger.info(f"export_xlsx() called - input: fileId={fileId}")
    record = crud.get_processed_payload(db, file_id=fileId)
    if not record:
        raise HTTPException(status_code=404, detail="fileId not found")
    
    # Get platform from upload record
    upload_record = db.query(models.Upload).filter(models.Upload.id == record.upload_id).first()
    platform = upload_record.platform.lower() if upload_record and upload_record.platform else "amazon"
    
    logger.info(f"Building Excel - platform={platform}, raw_count={len(record.raw_json) if record.raw_json else 0}, normalized_count={len(record.normalized_json) if record.normalized_json else 0}")
    
    # Use Flipkart exporter for Flipkart, Amazon exporter for others
    if platform == "flipkart":
        buffer = build_flipkart_excel_bytes(
            record.raw_json,
            record.normalized_json,
            record.payload_json,
        )
        logger.info(f"build_flipkart_excel_bytes() output: buffer_size={len(buffer)} bytes")
    else:
        buffer = exporter.build_excel_bytes(
            record.raw_json,
            record.normalized_json,
            record.payload_json,
        )
        logger.info(f"build_excel_bytes() output: buffer_size={len(buffer)} bytes")
    
    headers = {"Content-Disposition": f"attachment; filename=gstflow-{fileId}.xlsx"}
    logger.info(f"export_xlsx() output: filename=gstflow-{fileId}.xlsx, content_length={len(buffer)}")
    return Response(
        content=buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )
