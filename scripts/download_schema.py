#!/usr/bin/env python3
"""
Download the official GST JSON schema if network connectivity is available.
Falls back to local schema if download fails.
"""
from __future__ import annotations

import logging
import pathlib
import sys
import urllib.error
import urllib.request

SCHEMA_URL = "https://services.gst.gov.in/services/api/schema/gstr1"
TARGET_PATH = pathlib.Path(__file__).resolve().parents[1] / "server" / "schema" / "gst_schema.json"


def download_schema() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    logging.info("Attempting to download schema from %s", SCHEMA_URL)
    try:
        with urllib.request.urlopen(SCHEMA_URL, timeout=15) as response:  # nosec B310
            if response.status != 200:
                raise RuntimeError(f"Unexpected response status {response.status}")
            data = response.read()
        TARGET_PATH.write_bytes(data)
        logging.info("Schema written to %s", TARGET_PATH)
    except (urllib.error.URLError, OSError, RuntimeError) as exc:
        logging.warning("Could not download schema: %s", exc)
        logging.info("Continuing to use the bundled placeholder schema at %s", TARGET_PATH)


if __name__ == "__main__":
    try:
        download_schema()
    except Exception as error:  # pragma: no cover - defensive
        print(f"Failed to download schema: {error}", file=sys.stderr)
        sys.exit(1)






