#!/usr/bin/env bash
# Setup a python virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate 2>/dev/null || . .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "Setup complete. Run 'python app.py' to start the app on port 5000."