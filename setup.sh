#!/usr/bin/env bash
# Setup script to create virtual env and install requirements
python -m venv .venv
. .venv/bin/activate
pip install -U pip
pip install -r requirements.txt

echo "Setup complete. Activate with: . .venv/bin/activate"