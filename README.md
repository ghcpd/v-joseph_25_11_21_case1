# Flask Todo Management Dashboard

Modern Flask-based Todo dashboard with color-coding, deadlines, archiving, and drag-and-drop ordering. Runs on port **5000** and persists tasks in a **JSONL** file.

---

## ✨ Features

- **CRUD Tasks**: Add, view, edit, delete
- **Optional deadline** and rich description
- **Archive / Unarchive** tasks
- **Color picker** per task
- **Drag-and-drop ordering** (SortableJS) with server sync
- **JSONL storage** (`data/tasks.jsonl` by default)
- **Tailwind CSS (CDN)**, responsive, modern UI with hover/transition effects

---

## 🔧 Tech Stack

- **Backend**: Flask
- **Frontend**: Tailwind CSS (CDN), SortableJS, vanilla JS
- **Storage**: JSON Lines file

---

## 🚀 Quick Start

> **Prerequisite:** Python 3.9+ and a virtual environment `.venv` (Flask preinstalled per prompt). If not present, use `setup.sh`.

### 1) Setup (POSIX)
```bash
bash setup.sh
```

### 1b) Setup (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2) Run the app
```bash
python app.py
# visit http://localhost:5000
```

---

## 🗂 Data Storage

- Default file: `data/tasks.jsonl`
- Override with env var: `TASKS_FILE=/path/to/custom.jsonl python app.py`

Each line is one JSON object with fields: `id`, `title`, `description`, `deadline`, `color`, `archived`, `order`, `created_at`, `updated_at`.

---

## 📚 API Reference

| Method | Endpoint | Body | Description |
|--------|----------|------|-------------|
| GET | `/api/tasks` | – | List tasks `{active, archived}` sorted by `order` |
| POST | `/api/tasks` | `{title, description?, deadline?, color?}` | Create task |
| GET | `/api/tasks/<id>` | – | Get task detail |
| PUT | `/api/tasks/<id>` | Any of `{title, description, deadline, color}` | Update task |
| DELETE | `/api/tasks/<id>` | – | Delete task |
| POST | `/api/tasks/<id>/archive` | – | Archive task |
| POST | `/api/tasks/<id>/unarchive` | – | Unarchive task |
| POST | `/api/tasks/reorder` | `{ids: [...], archived: bool}` | Reorder tasks in the given list |
| GET | `/api/health` | – | Health check |

> **Note:** `deadline` uses ISO date-time strings. `reorder` applies within the active/archived bucket.

---

## 🧪 Tests

- Run all tests (POSIX): `bash run_test.sh`
- Run all tests (Windows):
	```powershell
	$env:TASKS_FILE = (python - <<'PY'
import tempfile; import os; print(tempfile.mktemp())
PY
	)
	pytest -q test_cases
	```

Tests use a temporary `TASKS_FILE` to avoid touching real data.

---

## 📁 Project Structure

```
app.py                  # Flask app entrypoint
data/tasks.jsonl        # JSONL store (created automatically)
templates/              # Jinja templates (Tailwind UI)
static/script.js        # Frontend logic (CRUD, drag-drop, modal)
requirements.txt        # Python deps
setup.sh                # Optional venv + deps setup
run_test.sh             # Test runner (pytest)
test_cases/test_app.py  # API tests via Flask test client
```

---

## 📝 Notes

- **Drag & drop**: Available on the **Active** list (SortableJS). Order is persisted.
- **Modal edits**: Click any task card to open detail & edit modal.
- **Colors**: Defaults to `#6366f1` (Tailwind indigo-500).
- **Production**: For multi-user or concurrent writes, consider a DB; JSONL is single-process safe via a file lock.

Enjoy organizing your tasks! 🎯

