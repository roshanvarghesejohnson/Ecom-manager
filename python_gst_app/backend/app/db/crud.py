"""CRUD helpers."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict

from sqlalchemy.orm import Session

from app.db import models


def create_upload(
    db: Session,
    *,
    filename: str,
    platform: str,
    seller_gstin: str | None,
    period: str | None,
    uploaded_by: str | None,
) -> models.Upload:
    upload = models.Upload(
        filename=filename,
        platform=platform,
        seller_gstin=seller_gstin,
        period=period,
        uploaded_by=uploaded_by,
        created_at=datetime.utcnow(),
    )
    db.add(upload)
    db.commit()
    db.refresh(upload)
    return upload


def create_job(db: Session, *, upload_id: int, job_type: str) -> models.Job:
    job = models.Job(upload_id=upload_id, type=job_type)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def log_audit(
    db: Session,
    *,
    action: str,
    payload: Dict[str, Any],
    user: str | None,
) -> models.AuditLog:
    record = models.AuditLog(action=action, payload=payload, user=user, created_at=datetime.utcnow())
    db.add(record)
    db.commit()
    return record


def create_processed_payload(
    db: Session,
    *,
    upload_id: int,
    file_id: str,
    payload: Dict[str, Any],
    normalized: list[Dict[str, Any]],
    raw: list[Dict[str, Any]],
) -> models.ProcessedPayload:
    record = models.ProcessedPayload(
        upload_id=upload_id,
        file_id=file_id,
        payload_json=payload,
        normalized_json=normalized,
        raw_json=raw,
        created_at=datetime.utcnow(),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_processed_payload(db: Session, file_id: str) -> models.ProcessedPayload | None:
    return (
        db.query(models.ProcessedPayload)
        .filter(models.ProcessedPayload.file_id == file_id)
        .one_or_none()
    )




