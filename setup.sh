#!/usr/bin/env bash
# Setup script for Unix-like environments. For Windows, run setup.ps1.
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
echo "Setup complete. Activate your venv with 'source .venv/bin/activate' or on Windows use '.venv\\Scripts\\Activate.ps1'"
