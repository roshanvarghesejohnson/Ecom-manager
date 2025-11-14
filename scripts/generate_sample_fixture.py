#!/usr/bin/env python3
"""
Generate a synthetic Amazon-style transaction CSV for local testing.
"""
from __future__ import annotations

import csv
import datetime as dt
import pathlib
import random

HEADERS = [
    "Invoice Number",
    "Invoice Date",
    "Transaction Type",
    "Order ID",
    "Quantity",
    "Item Description",
    "HSN",
    "SKU",
    "Total Item Value",
    "CGST Amount",
    "SGST Amount",
    "IGST Amount",
    "UTGST Amount",
    "Compensatory Cess",
    "Total Tax Amount",
    "Ship-To State",
    "Bill-From State",
    "Shipping Amount",
    "Promo Discounts",
    "Credit Note Number",
    "Credit Note Date",
    "Seller GSTIN",
]

STATES = ["Karnataka", "Maharashtra", "Delhi", "Tamil Nadu", "Telangana"]


def random_invoice(index: int) -> dict[str, str]:
    taxable = round(random.uniform(1000, 5000), 2)
    cgst = round(taxable * 0.09, 2)
    sgst = round(taxable * 0.09, 2)
    shipping = round(random.uniform(50, 150), 2)
    discount = round(random.uniform(0, 200), 2)
    total_tax = round(cgst + sgst, 2)
    invoice_value = round(taxable + total_tax + shipping - discount, 2)
    invoice_date = dt.date.today() - dt.timedelta(days=random.randint(0, 60))
    ship_state = random.choice(STATES)
    return {
        "Invoice Number": f"AMZ-{index:05d}",
        "Invoice Date": invoice_date.strftime("%Y-%m-%d"),
        "Transaction Type": "Invoice",
        "Order ID": f"OD{random.randint(100000,999999)}",
        "Quantity": "1",
        "Item Description": f"Sample Product {index}",
        "HSN": "1234",
        "SKU": f"SKU-{index:04d}",
        "Total Item Value": f"{taxable}",
        "CGST Amount": f"{cgst}",
        "SGST Amount": f"{sgst}",
        "IGST Amount": "0",
        "UTGST Amount": "0",
        "Compensatory Cess": "0",
        "Total Tax Amount": f"{total_tax}",
        "Ship-To State": ship_state,
        "Bill-From State": ship_state,
        "Shipping Amount": f"{shipping}",
        "Promo Discounts": f"{discount}",
        "Credit Note Number": "",
        "Credit Note Date": "",
        "Seller GSTIN": "27AAICA3918J1CT"
    }


def generate(count: int = 25) -> list[dict[str, str]]:
    return [random_invoice(i) for i in range(1, count + 1)]


def main() -> None:
    target = pathlib.Path.cwd() / "sample_amazon_transactions.csv"
    rows = generate()
    with target.open("w", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Generated {len(rows)} rows at {target}")


if __name__ == "__main__":
    main()






