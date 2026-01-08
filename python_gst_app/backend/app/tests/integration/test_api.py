from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

os.environ["DATABASE_URL"] = "sqlite:///./test_integration.db"

from fastapi.testclient import TestClient

from app.db import models
from app.db.session import engine
from app.main import app

models.Base.metadata.create_all(bind=engine)

client = TestClient(app)

SAMPLE_CSV = Path(__file__).resolve().parents[3] / "sample_data" / "amazon_min.csv"


def test_post_amazon():
    if not SAMPLE_CSV.exists():
        pytest.skip(f"Sample file not found: {SAMPLE_CSV}")
    files = {"file": (SAMPLE_CSV.name, SAMPLE_CSV.read_bytes(), "text/csv")}
    response = client.post("/api/gst/amazon", files=files)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["status"] == "ok"
    assert data["file"].startswith("GSTR1_from_amazon_")
    assert "b2cs" in data["json"]


def test_post_generate_with_payload():
    payload = [
        {
            "Invoice Number": "IN-010",
            "Invoice Date": "2025-07-03",
            "Ship To State": "Karnataka",
            "Tax Exclusive Gross": 500,
            "Igst Rate": 0,
            "Cgst Rate": 9,
            "Sgst Rate": 9,
            "Seller Gstin": "27ABCDE1234F1Z5",
        }
    ]
    response = client.post(
        "/api/gst/generate",
        data={"platform": "amazon", "payload": json.dumps(payload)},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["json"]["gstin"] == "27ABCDE1234F1Z5"
