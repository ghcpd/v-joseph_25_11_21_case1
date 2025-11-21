#!/usr/bin/env bash
set -euo pipefail

if [ ! -d ".venv" ]; then
  python -m venv .venv
fi

if [ -d ".venv/Scripts" ]; then
  # Windows
  # shellcheck disable=SC1091
  source ".venv/Scripts/activate"
else
  # shellcheck disable=SC1091
  source ".venv/bin/activate"
fi

python -m pip install --upgrade pip
pip install -r requirements.txt

echo "Environment ready. Activate with 'source .venv/bin/activate' (or Scripts on Windows)."
