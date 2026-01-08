"""Database models."""
from __future__ import annotations

from datetime import datetime
from enum import Enum as PyEnum
from typing import Any

from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class UploadStatus(str, PyEnum):
    pending = "pending"
    processed = "processed"
    failed = "failed"


class JobStatus(str, PyEnum):
    queued = "queued"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"


class Upload(Base):
    __tablename__ = "uploads"

    id = Column(Integer, primary_key=True)
    filename = Column(String(255), nullable=False)
    platform = Column(String(50), nullable=False)
    seller_gstin = Column(String(20), nullable=True)
    period = Column(String(6), nullable=True)
    status = Column(String(20), default=UploadStatus.pending.value, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    uploaded_by = Column(String(255), nullable=True)
    result_url = Column(String(512), nullable=True)

    jobs = relationship("Job", back_populates="upload", cascade="all, delete-orphan")


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True)
    upload_id = Column(Integer, ForeignKey("uploads.id", ondelete="CASCADE"), nullable=False)
    type = Column(String(50), nullable=False)
    status = Column(String(20), default=JobStatus.queued.value, nullable=False)
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)
    logs = Column(Text, nullable=True)

    upload = relationship("Upload", back_populates="jobs")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True)
    action = Column(String(100), nullable=False)
    payload = Column(JSON, nullable=True)
    user = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class ProcessedPayload(Base):
    __tablename__ = "processed_payloads"

    id = Column(Integer, primary_key=True)
    upload_id = Column(Integer, ForeignKey("uploads.id", ondelete="CASCADE"), nullable=False)
    file_id = Column(String(64), unique=True, nullable=False)
    payload_json = Column(JSON, nullable=False)
    normalized_json = Column(JSON, nullable=False)
    raw_json = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    upload = relationship("Upload", backref="processed_payload")
