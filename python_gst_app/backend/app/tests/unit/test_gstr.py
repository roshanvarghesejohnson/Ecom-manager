from __future__ import annotations

from app.services.gstr import generate_gstr1


def sample_invoices():
    return [
        {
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
            "tcs_igst_amount": 0.0,
            "tcs_cgst_amount": 0.0,
            "tcs_sgst_amount": 0.0,
        },
        {
            "invoice_number": "CN-002",
            "invoice_date": "2025-07-02",
            "ship_to_state": "Delhi",
            "principal_amount_basis": 800.0,
            "igst_tax": 144.0,
            "cgst_tax": 0.0,
            "sgst_tax": 0.0,
            "igst_rate": 18.0,
            "cgst_rate": 0.0,
            "sgst_rate": 0.0,
            "shipment_type": "Shipment",
            "tcs_igst_amount": 10.0,
            "tcs_cgst_amount": 0.0,
            "tcs_sgst_amount": 0.0,
        },
    ]


def test_generate_gstr1_groups():
    payload = generate_gstr1(sample_invoices(), "27ABCDE1234F1Z5", "092025", None)
    assert payload["gstin"] == "27ABCDE1234F1Z5"
    assert len(payload["b2cs"]) >= 2
    assert payload["supeco"]["clttx"][0]["igst"] == 10.0
    doc_types = {doc["doc_typ"] for doc in payload["doc_issue"]["doc_det"]}
    assert doc_types == {"INV", "CRN"}
