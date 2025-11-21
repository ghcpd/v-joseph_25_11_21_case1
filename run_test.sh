#!/usr/bin/env bash
# Quick test script: start server in background, run a few HTTP checks
python app.py &
PID=$!
echo "Server PID: $PID"
# wait for server to start
sleep 2
curl -s -X GET http://127.0.0.1:5000/api/tasks | jq
curl -s -X POST -H "Content-Type: application/json" -d '{"name":"test add","deadline":null}' http://127.0.0.1:5000/api/tasks
curl -s -X GET http://127.0.0.1:5000/api/tasks | jq
kill $PID
