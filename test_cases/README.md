This folder contains example testcases and scripts that demonstrate the main workflows.

Use these curl examples to interact with the running server (make sure the server is running on port 5000):

Create a task:
```bash
curl -X POST -H "Content-Type: application/json" -d '{"name": "Example Task", "description": "From curl"}' http://localhost:5000/api/tasks
```

List tasks:
```bash
curl http://localhost:5000/api/tasks
```

Archive a task:
```bash
curl -X POST http://localhost:5000/api/tasks/<TASK_ID>/archive
```

Reorder tasks:
```bash
curl -X POST -H "Content-Type: application/json" -d '{"order":["id1","id2"]}' http://localhost:5000/api/tasks/reorder
```
