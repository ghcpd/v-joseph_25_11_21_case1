# Flask Todo Dashboard

A lightweight Todo dashboard using Flask, Tailwind CSS (CDN), and SortableJS for drag-and-drop.

Run:

1. Activate venv: `. .venv/Scripts/Activate.ps1` (Windows PowerShell) or `source .venv/bin/activate` on Unix
2. Start: `python app.py`
3. Open http://localhost:5000

Features:
- Add/edit/delete tasks
- Archive/unarchive tasks
- Drag-and-drop reordering synced to server
- Data stored in `tasks.jsonl`

API:
- GET /api/tasks — list
- POST /api/tasks — create {name, deadline, color, notes}
- PUT /api/tasks/<id> — update
- DELETE /api/tasks/<id> — delete
- POST /api/tasks/reorder — reorder with body {order: [id,...]}

Testing:
- Use `run_test.ps1` or `run_test.sh` to run simple tests
- Or run `python test_cases/test_api.py`
