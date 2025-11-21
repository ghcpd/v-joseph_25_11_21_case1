# FocusFlow Flask Todo Dashboard

Modern Flask + Tailwind dashboard for creating, color-coding, reordering, archiving, and inspecting todo tasks. Data persists to a simple JSONL file (`data/tasks.jsonl`) so the app runs without a database.

## Quick Start

1. `./setup.sh` — ensures `.venv` exists and installs dependencies.
2. Activate the virtualenv (`source .venv/bin/activate` on Unix, `.venv\Scripts\activate` on Windows).
3. `python app.py` to launch on http://localhost:5000.

The UI is fully client-driven with SortableJS for drag-and-drop ordering, modals for add/edit, and a slide-over panel for task detail.

## Features

- Task CRUD with optional deadlines, descriptions, and custom colors.
- Archive/unarchive workflows with dedicated column.
- Drag-and-drop reordering synced to the server.
- Detail drawer with friendly date formatting and metadata.
- Smooth Tailwind CSS UI, gradient cards, hover/transition effects.
- JSONL persistence via `TaskStore`, enabling portable deployments.

## API

| Method & Path          | Description                            | Body Params                                                |
|------------------------|----------------------------------------|------------------------------------------------------------|
| `POST /tasks`          | Create a task                          | `name` (str), `description` (str), `deadline` (YYYY-MM-DD), `color` |
| `GET /tasks/<id>`      | Fetch a task                           | —                                                          |
| `PUT /tasks/<id>`      | Update task fields / archive toggle    | Any subset of `name`, `description`, `deadline`, `color`, `archived` |
| `DELETE /tasks/<id>`   | Remove a task                          | —                                                          |
| `POST /tasks/reorder`  | Persist ordered list of task ids       | `order`: array of task ids                                 |

All endpoints respond with JSON (except `DELETE`, which returns 204).

## Tests & Automation

- `pytest` targets `tests/` for unit + API tests.
- `run_test.sh` installs deps (via `setup.sh`), runs pytest, and executes a smoke API interaction.

## Project Structure

```
app.py                # Flask factory and routes
templates/            # Base layout + dashboard view
static/app.js         # Modal/detail interactions and SortableJS integration
tests/                # Pytest suite for TaskStore + API
test_cases/           # Manual verification scenarios
setup.sh / run_test.sh
requirements.txt / README.md
data/tasks.jsonl      # JSONL datastore (initially empty)
```

## Notes

- Default environment uses `.venv`; adjust scripts if you prefer another name.
- Tailwind and SortableJS are loaded via CDN for zero-build simplicity.
- Ensure the `data/` directory is writable so tasks persist between sessions.
