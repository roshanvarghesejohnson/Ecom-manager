"""Integration tests for multi-platform support (Amazon + Flipkart)."""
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

SAMPLE_DATA_DIR = Path(__file__).resolve().parents[3] / "sample_data"
AMAZON_CSV = SAMPLE_DATA_DIR / "amazon_min.csv"
FLIPKART_CSV = SAMPLE_DATA_DIR / "flipkart_min.csv"


# ============================================================================
# TEST 1: Amazon-only upload (Backward Compatibility)
# ============================================================================
def test_amazon_only_single_file_backward_compatibility():
    """Test that Amazon-only single file upload works exactly as before."""
    if not AMAZON_CSV.exists():
        pytest.skip(f"Sample file not found: {AMAZON_CSV}")
    
    # Test single file upload via /api/gst/generate (existing behavior)
    files = {"file": (AMAZON_CSV.name, AMAZON_CSV.read_bytes(), "text/csv")}
    response = client.post(
        "/api/gst/generate",
        files=files,
        data={"platform": "amazon", "period": "072025"},
    )
    
    assert response.status_code == 200, f"Response: {response.text}"
    data = response.json()
    
    # Verify response structure (unchanged)
    assert data["status"] == "ok"
    assert data["file"].startswith("GSTR1_from_amazon_")
    assert "fileId" in data
    assert "json" in data
    
    # Verify GST JSON structure
    gst_json = data["json"]
    assert "gstin" in gst_json
    assert "fp" in gst_json
    assert "b2cs" in gst_json
    assert isinstance(gst_json["b2cs"], list)


def test_amazon_only_multiple_files():
    """Test that multiple Amazon files are merged correctly (existing behavior)."""
    if not AMAZON_CSV.exists():
        pytest.skip(f"Sample file not found: {AMAZON_CSV}")
    
    # Upload same file twice to simulate multiple Amazon files
    files = [
        ("files", (AMAZON_CSV.name, AMAZON_CSV.read_bytes(), "text/csv")),
        ("files", (AMAZON_CSV.name, AMAZON_CSV.read_bytes(), "text/csv")),
    ]
    platforms = {AMAZON_CSV.name: "amazon"}
    
    response = client.post(
        "/api/gst/generate",
        files=files,
        data={"platforms": json.dumps(platforms), "period": "072025"},
    )
    
    assert response.status_code == 200, f"Response: {response.text}"
    data = response.json()
    
    # Should return merged result (same GSTIN)
    assert data["status"] == "ok"
    assert data["file"].startswith("GSTR1_merged_") or data["file"].startswith("GSTR1_from_amazon_")
    assert "json" in data
    assert "b2cs" in data["json"]


# ============================================================================
# TEST 2: Flipkart-only upload (New Functionality)
# ============================================================================
def test_flipkart_only_single_file():
    """Test that Flipkart single file upload works correctly."""
    if not FLIPKART_CSV.exists():
        pytest.skip(f"Sample file not found: {FLIPKART_CSV}")
    
    files = {"file": (FLIPKART_CSV.name, FLIPKART_CSV.read_bytes(), "text/csv")}
    response = client.post(
        "/api/gst/generate",
        files=files,
        data={"platform": "flipkart", "period": "072025"},
    )
    
    assert response.status_code == 200, f"Response: {response.text}"
    data = response.json()
    
    # Verify response structure
    assert data["status"] == "ok"
    assert data["file"].startswith("GSTR1_from_flipkart_")
    assert "fileId" in data
    assert "json" in data
    
    # Verify GST JSON structure
    gst_json = data["json"]
    assert "gstin" in gst_json
    assert "fp" in gst_json
    assert "b2cs" in gst_json
    assert isinstance(gst_json["b2cs"], list)


def test_flipkart_only_multiple_files():
    """Test that multiple Flipkart files are merged correctly."""
    if not FLIPKART_CSV.exists():
        pytest.skip(f"Sample file not found: {FLIPKART_CSV}")
    
    # Upload same file twice to simulate multiple Flipkart files
    files = [
        ("files", (FLIPKART_CSV.name, FLIPKART_CSV.read_bytes(), "text/csv")),
        ("files", (FLIPKART_CSV.name, FLIPKART_CSV.read_bytes(), "text/csv")),
    ]
    platforms = {FLIPKART_CSV.name: "flipkart"}
    
    response = client.post(
        "/api/gst/generate",
        files=files,
        data={"platforms": json.dumps(platforms), "period": "072025"},
    )
    
    assert response.status_code == 200, f"Response: {response.text}"
    data = response.json()
    
    # Should return merged result
    assert data["status"] == "ok"
    assert "json" in data
    assert "b2cs" in data["json"]


def test_flipkart_auto_detection():
    """Test that Flipkart files can be auto-detected."""
    if not FLIPKART_CSV.exists():
        pytest.skip(f"Sample file not found: {FLIPKART_CSV}")
    
    files = {"file": (FLIPKART_CSV.name, FLIPKART_CSV.read_bytes(), "text/csv")}
    response = client.post(
        "/api/gst/generate",
        files=files,
        data={"platform": "auto", "period": "072025"},
    )
    
    assert response.status_code == 200, f"Response: {response.text}"
    data = response.json()
    
    # Should auto-detect as Flipkart
    assert data["status"] == "ok"
    assert data["file"].startswith("GSTR1_from_flipkart_")


# ============================================================================
# TEST 3: Mixed Amazon + Flipkart uploads
# ============================================================================
def test_mixed_platforms_same_gstin():
    """Test mixed Amazon + Flipkart uploads with same GSTIN (should merge)."""
    if not AMAZON_CSV.exists() or not FLIPKART_CSV.exists():
        pytest.skip("Sample files not found")
    
    files = [
        ("files", (AMAZON_CSV.name, AMAZON_CSV.read_bytes(), "text/csv")),
        ("files", (FLIPKART_CSV.name, FLIPKART_CSV.read_bytes(), "text/csv")),
    ]
    platforms = {
        AMAZON_CSV.name: "amazon",
        FLIPKART_CSV.name: "flipkart",
    }
    
    response = client.post(
        "/api/gst/generate",
        files=files,
        data={"platforms": json.dumps(platforms), "period": "072025"},
    )
    
    assert response.status_code == 200, f"Response: {response.text}"
    data = response.json()
    
    # Should merge into one result if same GSTIN
    # OR return platform-wise results if different GSTINs
    if data.get("status") == "ok":
        # Same GSTIN: merged result
        assert "json" in data
        assert "b2cs" in data["json"]
        assert data["file"].startswith("GSTR1_merged_")
    else:
        # Different GSTINs: platform-wise results
        assert data.get("status") in ["success", "partial_success"]
        assert "results" in data
        assert isinstance(data["results"], list)
        assert len(data["results"]) >= 2
        
        # Verify both platforms are present
        platforms_found = {r["platform"] for r in data["results"]}
        assert "amazon" in platforms_found
        assert "flipkart" in platforms_found


def test_mixed_platforms_different_gstin():
    """Test mixed platforms with different GSTINs (should return separate results)."""
    if not AMAZON_CSV.exists() or not FLIPKART_CSV.exists():
        pytest.skip("Sample files not found")
    
    # Create a Flipkart file with different GSTIN
    flipkart_content = FLIPKART_CSV.read_text()
    flipkart_content = flipkart_content.replace("27ABCDE1234F1Z5", "29XYZDE5678G2H6")
    
    files = [
        ("files", (AMAZON_CSV.name, AMAZON_CSV.read_bytes(), "text/csv")),
        ("files", ("flipkart_different.csv", flipkart_content.encode(), "text/csv")),
    ]
    platforms = {
        AMAZON_CSV.name: "amazon",
        "flipkart_different.csv": "flipkart",
    }
    
    response = client.post(
        "/api/gst/generate",
        files=files,
        data={"platforms": json.dumps(platforms), "period": "072025"},
    )
    
    assert response.status_code == 200, f"Response: {response.text}"
    data = response.json()
    
    # Should return platform-wise results
    assert data.get("status") in ["success", "partial_success"]
    assert "results" in data
    assert isinstance(data["results"], list)
    assert len(data["results"]) >= 2
    
    # Verify both platforms are present
    platforms_found = {r["platform"] for r in data["results"]}
    assert "amazon" in platforms_found
    assert "flipkart" in platforms_found
    
    # Verify each result has its own GSTIN
    for result in data["results"]:
        if result["status"] == "success":
            assert "gst_json" in result
            assert "gstin" in result["gst_json"]


def test_mixed_platforms_partial_failure():
    """Test that Flipkart failure doesn't break Amazon processing."""
    if not AMAZON_CSV.exists():
        pytest.skip("Sample files not found")
    
    # Create an invalid Flipkart file (missing required columns)
    invalid_flipkart_content = "Invalid,Columns\nValue1,Value2\n"
    
    files = [
        ("files", (AMAZON_CSV.name, AMAZON_CSV.read_bytes(), "text/csv")),
        ("files", ("invalid_flipkart.csv", invalid_flipkart_content.encode(), "text/csv")),
    ]
    platforms = {
        AMAZON_CSV.name: "amazon",
        "invalid_flipkart.csv": "flipkart",
    }
    
    response = client.post(
        "/api/gst/generate",
        files=files,
        data={"platforms": json.dumps(platforms), "period": "072025"},
    )
    
    # Should return partial_success
    assert response.status_code == 200, f"Response: {response.text}"
    data = response.json()
    
    assert data.get("status") == "partial_success"
    assert "results" in data
    assert isinstance(data["results"], list)
    
    # Amazon should succeed
    amazon_results = [r for r in data["results"] if r["platform"] == "amazon"]
    assert len(amazon_results) > 0
    assert amazon_results[0]["status"] == "success"
    
    # Flipkart should fail
    flipkart_results = [r for r in data["results"] if r["platform"] == "flipkart"]
    assert len(flipkart_results) > 0
    assert flipkart_results[0]["status"] == "error"
    assert "error" in flipkart_results[0]


def test_amazon_via_amazon_endpoint_unchanged():
    """Test that /api/gst/amazon endpoint still works (backward compatibility)."""
    if not AMAZON_CSV.exists():
        pytest.skip(f"Sample file not found: {AMAZON_CSV}")
    
    files = {"file": (AMAZON_CSV.name, AMAZON_CSV.read_bytes(), "text/csv")}
    response = client.post("/api/gst/amazon", files=files, data={"period": "072025"})
    
    assert response.status_code == 200, f"Response: {response.text}"
    data = response.json()
    
    # Verify unchanged behavior
    assert data["status"] == "ok"
    assert data["file"].startswith("GSTR1_from_amazon_")
    assert "b2cs" in data["json"]

