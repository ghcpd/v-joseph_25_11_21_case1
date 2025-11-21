#!/usr/bin/env bash
set -euo pipefail

if [ ! -d ".venv" ]; then
	python -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "Environment ready. Activate with: source .venv/bin/activate"

