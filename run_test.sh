#!/usr/bin/env bash
set -euo pipefail

echo "Running unit tests..."
pytest -q test_cases || { echo "Unit tests failed"; exit 1; }

echo "Unit tests passed — running quick e2e smoke test"
# start server in background
python app.py > /tmp/flask_test_server.log 2>&1 &
PID=$!
sleep 1

# basic smoke tests
curl -sS -X POST -H "Content-Type: application/json" -d '{"name":"smoke","details":"e2e","deadline":"","color":"bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500"}' http://127.0.0.1:5000/api/tasks || true
curl -sS http://127.0.0.1:5000/ || true

kill $PID || true

echo "Smoke test done. Server logs: /tmp/flask_test_server.log"
