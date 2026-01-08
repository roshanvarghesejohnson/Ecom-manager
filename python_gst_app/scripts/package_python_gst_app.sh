#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUTPUT_NAME="${1:-python_gst_app.zip}"
OUTPUT_PATH="${ROOT_DIR}/../${OUTPUT_NAME}"

echo "📦 Bundling python_gst_app into ${OUTPUT_PATH}"
rm -f "${OUTPUT_PATH}"

pushd "${ROOT_DIR}" >/dev/null
zip -r "${OUTPUT_PATH}" ./ \
  -x "*__pycache__*" \
  -x "*.pyc" \
  -x "*.pyo" \
  -x "*.log" \
  -x ".venv/*" \
  -x "backend/.venv/*" \
  -x "frontend/node_modules/*" \
  -x "backend/.pytest_cache/*" \
  -x "backend/test_integration.db" \
  -x "*.DS_Store"
popd >/dev/null

echo "✅ Archive created at ${OUTPUT_PATH}"





