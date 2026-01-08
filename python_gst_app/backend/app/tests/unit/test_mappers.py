from __future__ import annotations

import pytest

from app.services.mapper_amazon import map_amazon_rows
from app.services.mapper_flipkart import map_flipkart_rows


def _base_row():
    return {
        "Invoice Number": "IN-001",
        "Invoice Date": "2025-07-01",
        "Ship To State": "Karnataka",
        "Tax Exclusive Gross": 1000.0,
        "Igst Tax": 0.0,
        "Cgst Tax": 90.0,
        "Sgst Tax": 90.0,
        "Igst Rate": 0.0,
        "Cgst Rate": 9.0,
        "Sgst Rate": 9.0,
        "Transaction Type": "Shipment",
        "Seller Gstin": "27ABCDE1234F1Z5",
    }


def test_map_amazon_rows_success():
    invoices, seller = map_amazon_rows([_base_row()])
    assert seller == "27ABCDE1234F1Z5"
    assert invoices[0]["invoice_number"] == "IN-001"


def test_map_amazon_missing_field():
    row = _base_row()
    del row["Invoice Number"]
    with pytest.raises(ValueError):
        map_amazon_rows([row])


def test_map_flipkart_success():
    # Flipkart mapper still uses normalized keys
    flipkart_row = {
        "invoice_number": "IN-001",
        "invoice_date": "2025-07-01",
        "ship_to_state": "Karnataka",
        "principal_amount_basis": 1000.0,
        "igst_tax": 0.0,
        "cgst_tax": 90.0,
        "sgst_tax": 90.0,
        "igst_rate": 0.0,
        "cgst_rate": 9.0,
        "sgst_rate": 9.0,
        "shipment_type": "Shipment",
        "seller_gstin": "27ABCDE1234F1Z5",
    }
    invoices, seller = map_flipkart_rows([flipkart_row])
    assert invoices[0]["ship_to_state"] == "Karnataka"
    assert seller == "27ABCDE1234F1Z5"
