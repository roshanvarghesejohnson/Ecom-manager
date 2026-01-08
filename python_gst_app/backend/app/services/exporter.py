"""Excel export helpers."""
from __future__ import annotations

import io
import logging
from typing import Any, Dict, List

import pandas as pd

logger = logging.getLogger(__name__)


def build_excel_bytes(
    raw_inputs: List[Dict[str, Any]],
    normalized_rows: List[Dict[str, Any]],
    gst_payload: Dict[str, Any],
) -> bytes:
    logger.info(f"build_excel_bytes() called - input: raw_inputs_count={len(raw_inputs)}, normalized_rows_count={len(normalized_rows)}, gst_payload_keys={list(gst_payload.keys()) if isinstance(gst_payload, dict) else 'not_dict'}")
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        if raw_inputs:
            pd.DataFrame(raw_inputs).to_excel(writer, sheet_name="RawInputs", index=False)
        if normalized_rows:
            pd.DataFrame(normalized_rows).to_excel(writer, sheet_name="Normalized", index=False)

        summary_data = {
            "total_invoices": len(normalized_rows),
            "total_b2cs": len(gst_payload.get("b2cs", [])),
        }
        pd.DataFrame([summary_data]).to_excel(writer, sheet_name="Aggregates", index=False)

        pd.DataFrame(
            [{"gst_payload": gst_payload}],
        ).to_excel(writer, sheet_name="FinalITRPreview", index=False)

    result = buffer.getvalue()
    logger.info(f"build_excel_bytes() output: buffer_size={len(result)} bytes")
    return result



