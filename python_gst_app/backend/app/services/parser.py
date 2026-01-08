"""CSV/XLSX parsing helpers."""
from __future__ import annotations

import logging
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Iterable

import pandas as pd
import yaml
from fastapi import HTTPException, UploadFile, status

logger = logging.getLogger(__name__)

DEFAULT_ALIAS_MAP = {
    "invoice_number": ["invoice number", "invoice_no", "invoice", "document number"],
    "invoice_date": ["invoice date", "date", "document date"],
    "order_id": ["order id", "order", "order_identifier"],
    "principal_amount_basis": [
        "principal amount",
        "tax exclusive amount",
        "item price",
        "taxable value",
    ],
    "igst_tax": ["igst amount", "igst_tax"],
    "cgst_tax": ["cgst amount", "cgst_tax"],
    "sgst_tax": ["sgst amount", "sgst_tax"],
    "igst_rate": ["igst rate"],
    "cgst_rate": ["cgst rate"],
    "sgst_rate": ["sgst rate"],
    "ship_to_state": ["ship to state", "ship_state", "ship-state"],
    "seller_gstin": ["seller gstin", "merchant gstin"],
    "shipment_type": ["transaction type", "type"],
    "tcs_igst_amount": ["tcs igst amount", "tcs_igst"],
    "tcs_cgst_amount": ["tcs cgst amount", "tcs_cgst"],
    "tcs_sgst_amount": ["tcs sgst amount", "tcs_sgst"],
}

STATE_CODE_MAP = {
    "andhra pradesh": "37",
    "arunachal pradesh": "12",
    "assam": "18",
    "bihar": "10",
    "chhattisgarh": "22",
    "delhi": "07",
    "goa": "30",
    "gujarat": "24",
    "haryana": "06",
    "himachal pradesh": "02",
    "jammu and kashmir": "01",
    "jharkhand": "20",
    "karnataka": "29",
    "kerala": "32",
    "madhya pradesh": "23",
    "maharashtra": "27",
    "manipur": "14",
    "meghalaya": "17",
    "mizoram": "15",
    "nagaland": "13",
    "odisha": "21",
    "punjab": "03",
    "rajasthan": "08",
    "sikkim": "11",
    "tamil nadu": "33",
    "telangana": "36",
    "tripura": "16",
    "uttar pradesh": "09",
    "uttarakhand": "05",
    "west bengal": "19",
}


def _load_alias_map() -> dict[str, list[str]]:
    config_path = Path(__file__).resolve().parents[1] / "config" / "alias_map.yml"
    if config_path.exists():
        data = yaml.safe_load(config_path.read_text()) or {}
        return {**DEFAULT_ALIAS_MAP, **data}
    return DEFAULT_ALIAS_MAP


ALIAS_MAP = _load_alias_map()


def _normalize_header(header: str) -> str:
    return (
        header.strip()
        .lower()
        .replace("-", "_")
        .replace(" ", "_")
    )


def clean_number(value: Any) -> float:
    logger.debug(f"clean_number() called - input: value={value}, type={type(value)}")
    if value is None or value == "":
        result = 0.0
        logger.debug(f"clean_number() output: {result} (empty/null)")
        return result
    if isinstance(value, (int, float)):
        result = float(value)
        logger.debug(f"clean_number() output: {result}")
        return result
    text = str(value)
    stripped = "".join(ch for ch in text if ch.isdigit() or ch in ".-")
    if stripped in ("", "-", ".", "-."):
        result = 0.0
        logger.debug(f"clean_number() output: {result} (invalid format)")
        return result
    try:
        result = float(stripped)
        logger.debug(f"clean_number() output: {result}")
        return result
    except ValueError:
        result = 0.0
        logger.debug(f"clean_number() output: {result} (ValueError)")
        return result


def normalize_date(value: Any) -> str:
    logger.debug(f"normalize_date() called - input: value={value}, type={type(value)}")
    if value in (None, ""):
        result = ""
        logger.debug(f"normalize_date() output: '{result}' (empty)")
        return result
    if isinstance(value, datetime):
        result = value.date().isoformat()
        logger.debug(f"normalize_date() output: '{result}' (datetime)")
        return result
    if isinstance(value, date):
        result = value.isoformat()
        logger.debug(f"normalize_date() output: '{result}' (date)")
        return result
    if isinstance(value, (int, float)):
        base = datetime(1899, 12, 30)
        result = (base + timedelta(days=float(value))).date().isoformat()
        logger.debug(f"normalize_date() output: '{result}' (numeric)")
        return result
    text = str(value).strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y"):
        try:
            result = datetime.strptime(text, fmt).date().isoformat()
            logger.debug(f"normalize_date() output: '{result}' (parsed with {fmt})")
            return result
        except ValueError:
            continue
    logger.debug(f"normalize_date() output: '{text}' (unparsed)")
    return text


def _map_headers(columns: Iterable[str]) -> dict[str, str]:
    logger.info(f"_map_headers() called - input: columns_count={len(list(columns))}, columns={list(columns)[:10]}")
    lookup = { _normalize_header(col): col for col in columns }
    mapping: dict[str, str] = {}
    for canonical, aliases in ALIAS_MAP.items():
        for alias in aliases + [canonical]:
            normalized = _normalize_header(alias)
            if normalized in lookup:
                mapping[canonical] = lookup[normalized]
                break
    logger.info(f"_map_headers() output: mapping_count={len(mapping)}, mapped_keys={list(mapping.keys())}")
    return mapping


def _coerce_row(row: pd.Series, mapping: dict[str, str]) -> dict[str, Any]:
    logger.debug(f"_coerce_row() called - input: row_index={row.name if hasattr(row, 'name') else 'unknown'}, mapping_keys={list(mapping.keys())}")
    result: dict[str, Any] = {}
    for canonical, column in mapping.items():
        result[canonical] = row.get(column)
    result["invoice_date"] = normalize_date(result.get("invoice_date"))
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
    result["shipment_type"] = (result.get("shipment_type") or "Shipment").strip()
    result["ship_to_state"] = (result.get("ship_to_state") or "").strip()
    result["seller_gstin"] = (result.get("seller_gstin") or "").strip()
    logger.debug(f"_coerce_row() output: result_keys={list(result.keys())}, invoice_number={result.get('invoice_number')}")
    return result


def _quarter_bounds(period: str) -> tuple[date, date]:
    if len(period) != 6:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="period must be MMYYYY")
    month = int(period[:2])
    year = int(period[2:])
    quarter_index = (month - 1) // 3
    start_month = quarter_index * 3 + 1
    start = date(year, start_month, 1)
    end_month = start_month + 2
    end = date(year, end_month, 28) + timedelta(days=4)
    end = end - timedelta(days=end.day)
    return start, end


def _filter_period(records: list[dict[str, Any]], period: str | None) -> list[dict[str, Any]]:
    logger.info(f"_filter_period() called - input: records_count={len(records)}, period={period}")
    if not period:
        logger.info(f"_filter_period() output: {len(records)} records (no period filter)")
        return records
    start, end = _quarter_bounds(period)
    filtered = []
    for record in records:
        try:
            rec_date = date.fromisoformat(record["invoice_date"])
        except Exception:
            continue
        if start <= rec_date <= end:
            filtered.append(record)
    logger.info(f"_filter_period() output: filtered_count={len(filtered)}, date_range={start} to {end}")
    return filtered


def parse_upload(upload: UploadFile, platform: str, period: str | None) -> list[dict[str, Any]]:
    """Parse an uploaded CSV/XLSX file into normalized dictionaries."""
    logger.info(f"parse_upload() called - input: filename={upload.filename}, platform={platform}, period={period}")
    raw = upload.file.read()
    upload.file.seek(0)
    buffer = pd.io.common.BytesIO(raw)
    logger.info(f"File read - size={len(raw)} bytes")
    try:
        if upload.filename and upload.filename.lower().endswith(".xlsx"):
            frame = pd.read_excel(buffer)
            logger.info(f"Read Excel file - rows={len(frame)}, columns={len(frame.columns)}")
        else:
            frame = pd.read_csv(buffer)
            logger.info(f"Read CSV file - rows={len(frame)}, columns={len(frame.columns)}")
    except Exception as exc:  # pragma: no cover
        logger.error(f"Failed to parse file: {exc}")
        raise HTTPException(status_code=400, detail=f"Failed to parse file: {exc}") from exc

    frame = frame.dropna(how="all")
    if frame.empty:
        logger.error("Uploaded file is empty")
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    mapping = _map_headers(frame.columns)
    missing = {"invoice_number", "invoice_date", "principal_amount_basis"} - mapping.keys()
    if missing:
        logger.error(f"Missing required columns: {missing}")
        raise HTTPException(
            status_code=400,
            detail=f"Missing required columns: {', '.join(sorted(missing))}",
        )

    normalized: list[dict[str, Any]] = []
    for _, row in frame.iterrows():
        normalized.append(_coerce_row(row, mapping))

    # result = _filter_period(normalized, period)
    result = normalized
    logger.info(f"parse_upload() output: records_count={len(result)}")
    return result


__all__ = [
    "parse_upload",
    "STATE_CODE_MAP",
    "clean_number",
    "normalize_date",
]
