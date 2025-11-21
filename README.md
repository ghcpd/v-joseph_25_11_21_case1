# Flask Todo Dashboard

This is a lightweight, modern Todo Dashboard built with Flask, TailwindCSS (via CDN), and SortableJS for drag-and-drop reordering. Tasks are persisted in a JSONL file (each line is a JSON object) in `data/tasks.jsonl`.

Features:
- Add, edit, delete tasks
- Archive / Unarchive
- Change task color (via color picker)
- Drag-and-drop reorder (client-side, synced to server)
- Task detail view

## Run
- Recommended: create a virtual environment and install dependencies

For Windows (PowerShell):
```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt
python app.py
```

For Unix-like systems (bash):
```bash
python -m venv .venv; source .venv/bin/activate; pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

## Project Layout
- `app.py`: main Flask app and API
- `templates/`: HTML templates used by Flask
- `static/js/main.js`: client-side logic and SortableJS usage
- `data/tasks.jsonl`: JSONL file used to store tasks
- `tests/`: pytest testcases for the API
- `run_test.sh` & `run_test.ps1`: run tests
- `setup.sh` & `setup.ps1`: environment setup scripts

## API Endpoints
- GET /api/tasks - list tasks
- POST /api/tasks - create a task (json: name, description, deadline, color)
- PUT /api/tasks/<id> - update a task
- DELETE /api/tasks/<id> - delete a task
- POST /api/tasks/<id>/archive - archive
- POST /api/tasks/<id>/unarchive - unarchive
- POST /api/tasks/reorder - reorder tasks (json: {order: [id1,id2,..]})

## Tests
Run unit tests using pytest:
```bash
pytest -q
```

## Notes
- UI uses Tailwind CDN for quick setup. No build step required.
- SortableJS is loaded via CDN for drag-and-drop interactions.
- The app is not hardened for concurrent disk writes; it works for small deployments and local usage.
