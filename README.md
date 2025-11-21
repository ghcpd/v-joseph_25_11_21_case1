# Flask Todo Dashboard

A modern Todo Task Management Dashboard built with Flask, Tailwind CSS, and SortableJS. Tasks are stored locally in JSONL format (one JSON object per line) for simplicity.

## Features

- Run with: `python app.py` (default port 5000)
- Dashboard at: http://localhost:5000
- Create, edit, delete tasks
- Archive / Unarchive tasks
- Client-side drag-and-drop reordering with server sync (SortableJS)
- Task color selection
- Responsive, modern UI using Tailwind CSS (via CDN)
- Quick tests included: `pytest` in `test_cases/`

## Files

- `app.py` — Flask application and API endpoints
- `templates/` — Jinja2 templates (index, task detail, 404)
- `static/` — client JS and custom CSS
- `data/tasks.jsonl` — persisted tasks (created at runtime)
- `test_cases/test_app.py` — automated tests (pytest)
- `requirements.txt`, `setup.sh`, `run_test.sh` — helpers

## Running locally

1. (Optional) Create and activate a virtual environment:

- Linux / macOS:

  python -m venv .venv; source .venv/bin/activate

- Windows PowerShell:

  python -m venv .venv; .\.venv\Scripts\Activate.ps1

2. Install dependencies:

  pip install -r requirements.txt

3. Start the app:

  python app.py

4. Open http://localhost:5000 in your browser.

## Tests / Smoke checks

Run unit tests:

  pytest -q test_cases

A convenience script `run_test.sh` runs unit tests and a simple smoke test (for bash-compatible shells).

---

If you want this to be packaged for production, swap JSONL to a proper DB and add authentication.

