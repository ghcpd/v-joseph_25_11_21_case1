#!/usr/bin/env bash
set -euo pipefail

./setup.sh >/dev/null

if [ -d ".venv/Scripts" ]; then
  # shellcheck disable=SC1091
  source ".venv/Scripts/activate"
else
  # shellcheck disable=SC1091
  source ".venv/bin/activate"
fi

export FLASK_ENV=testing

pytest -q

python <<'PY'
from app import create_app
app = create_app({"TESTING": True, "TASKS_DATA_FILE": "test_smoke.jsonl"})
client = app.test_client()
resp = client.post("/tasks", json={"name": "Smoke Test", "description": "Ensure API works", "color": "#0ea5e9"})
task_id = resp.get_json()["id"]
print(f"Smoke task created with id: {task_id}")
client.delete(f"/tasks/{task_id}")
PY

rm -f test_smoke.jsonl
echo "All checks passed."
