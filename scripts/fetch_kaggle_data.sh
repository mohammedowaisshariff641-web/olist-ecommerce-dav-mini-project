#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "\${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT_DIR/data/raw"
if ! command -v kaggle >/dev/null 2>&1; then
  echo "Kaggle CLI is not installed. Run: python -m pip install kaggle"
  exit 1
fi
echo "Downloading the Olist dataset from the official Kaggle dataset page..."
kaggle datasets download -d olistbr/brazilian-ecommerce -p "$ROOT_DIR/data/raw" --unzip
echo "Download complete. Files available in data/raw/"
