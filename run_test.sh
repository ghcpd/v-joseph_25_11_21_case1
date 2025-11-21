#!/usr/bin/env bash
set -euo pipefail

# Activate venv if present
if [ -d ".venv" ]; then
	# shellcheck disable=SC1091
	source .venv/bin/activate
fi

export TASKS_FILE=$(mktemp)
trap 'rm -f "$TASKS_FILE"' EXIT

PYTHONPATH=.
pytest -q test_cases

echo "Tests completed."

