from __future__ import annotations

import datetime as dt
import json
import threading
import uuid
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from flask import Flask, abort, current_app, jsonify, render_template, request

DEFAULT_TASK_COLOR = "#6366f1"


class TaskStore:
    """Simple JSONL-backed persistence layer."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def _load(self) -> List[Dict[str, Any]]:
        if not self.path.exists():
            return []
        records: List[Dict[str, Any]] = []
        with self.path.open("r", encoding="utf-8") as handle:
            for raw in handle:
                raw = raw.strip()
                if not raw:
                    continue
                try:
                    records.append(json.loads(raw))
                except json.JSONDecodeError:
                    continue
        records.sort(key=lambda record: record.get("order", 0))
        return records

    def _dump(self, tasks: Iterable[Dict[str, Any]]) -> None:
        tmp_path = self.path.with_suffix(".tmp")
        with tmp_path.open("w", encoding="utf-8") as handle:
            for task in tasks:
                handle.write(json.dumps(task))
                handle.write("\n")
        tmp_path.replace(self.path)

    def all(self) -> List[Dict[str, Any]]:
        with self._lock:
            return self._load()

    def get(self, task_id: str) -> Dict[str, Any]:
        with self._lock:
            tasks = self._load()
        for task in tasks:
            if task.get("id") == task_id:
                return task
        raise KeyError(task_id)

    def add(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            tasks = self._load()
            record = dict(payload)
            record["id"] = record.get("id") or uuid.uuid4().hex
            record["order"] = len(tasks)
            tasks.append(record)
            self._dump(tasks)
            return record

    def update(self, task_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            tasks = self._load()
            for task in tasks:
                if task.get("id") == task_id:
                    for key, value in updates.items():
                        if key in {"id", "order"}:
                            continue
                        task[key] = value
                    self._dump(tasks)
                    return task
        raise KeyError(task_id)

    def delete(self, task_id: str) -> bool:
        with self._lock:
            tasks = self._load()
            filtered = [task for task in tasks if task.get("id") != task_id]
            if len(filtered) == len(tasks):
                return False
            for idx, task in enumerate(filtered):
                task["order"] = idx
            self._dump(filtered)
            return True

    def reorder(self, ordered_ids: List[str]) -> List[Dict[str, Any]]:
        with self._lock:
            tasks = self._load()
            lookup = {task["id"]: task for task in tasks if "id" in task}
            missing = [task_id for task_id in ordered_ids if task_id not in lookup]
            if missing:
                raise KeyError(", ".join(missing))
            ordered: List[Dict[str, Any]] = []
            for idx, task_id in enumerate(ordered_ids):
                task = lookup[task_id]
                task["order"] = idx
                ordered.append(task)
            remaining = [task for task in tasks if task.get("id") not in ordered_ids]
            remaining.sort(key=lambda item: item.get("order", 0))
            for offset, task in enumerate(remaining, start=len(ordered)):
                task["order"] = offset
                ordered.append(task)
            self._dump(ordered)
            return ordered


def create_app(test_config: Optional[Dict[str, Any]] = None) -> Flask:
    flask_app = Flask(__name__)
    flask_app.config.update(
        JSON_SORT_KEYS=False,
        TASKS_DATA_FILE=Path("data/tasks.jsonl"),
    )
    if test_config:
        flask_app.config.update(test_config)
    data_path = Path(flask_app.config["TASKS_DATA_FILE"])
    flask_app.config["TASKS_STORE"] = TaskStore(data_path)
    register_routes(flask_app)
    return flask_app


def get_store() -> TaskStore:
    return current_app.config["TASKS_STORE"]


def register_routes(app: Flask) -> None:
    @app.get("/")
    def index() -> str:
        tasks = [decorate_task(item) for item in get_store().all()]
        active = [task for task in tasks if not task["archived"]]
        archived = [task for task in tasks if task["archived"]]
        return render_template("index.html", active_tasks=active, archived_tasks=archived)

    @app.post("/tasks")
    def create_task():
        payload = payload_from_request(
            require_name=True,
            allow_archive_toggle=False,
            force_color_default=True,
        )
        payload.setdefault("description", "")
        payload.setdefault("deadline", None)
        payload["color"] = payload.get("color") or DEFAULT_TASK_COLOR
        payload["archived"] = False
        payload["created_at"] = dt.datetime.utcnow().isoformat() + "Z"
        created = get_store().add(payload)
        return jsonify(decorate_task(created)), 201

    @app.get("/tasks/<task_id>")
    def get_task(task_id: str):
        try:
            task = get_store().get(task_id)
        except KeyError:
            abort(404, description="Task not found")
        return jsonify(decorate_task(task))

    @app.put("/tasks/<task_id>")
    def update_task(task_id: str):
        updates = payload_from_request(require_name=False)
        if not updates:
            abort(400, description="No updates supplied")
        try:
            updated = get_store().update(task_id, updates)
        except KeyError:
            abort(404, description="Task not found")
        return jsonify(decorate_task(updated))

    @app.delete("/tasks/<task_id>")
    def delete_task(task_id: str):
        deleted = get_store().delete(task_id)
        if not deleted:
            abort(404, description="Task not found")
        return ("", 204)

    @app.post("/tasks/reorder")
    def reorder_tasks():
        payload = request.get_json(silent=True) or {}
        order = payload.get("order")
        if not isinstance(order, list):
            abort(400, description="Order must be a list of task ids")
        try:
            get_store().reorder([str(task_id) for task_id in order])
        except KeyError as exc:
            abort(404, description=f"Unknown task id: {exc}")
        return jsonify({"status": "ok"})


def payload_from_request(
    require_name: bool = False,
    allow_archive_toggle: bool = True,
    force_color_default: bool = False,
) -> Dict[str, Any]:
    raw = request.get_json(silent=True)
    if raw is None:
        raw = request.form.to_dict(flat=True)
    raw = raw or {}
    result: Dict[str, Any] = {}
    name_value = raw.get("name", "")
    if isinstance(name_value, str):
        name_value = name_value.strip()
    else:
        name_value = str(name_value).strip()
    if require_name and not name_value:
        abort(400, description="Task name is required")
    if name_value:
        result["name"] = name_value
    if "description" in raw:
        result["description"] = str(raw.get("description", "")).strip()
    if "deadline" in raw:
        result["deadline"] = normalize_deadline(raw.get("deadline"))
    color_value = raw.get("color")
    if force_color_default or color_value is not None:
        result["color"] = sanitize_color(color_value)
    if allow_archive_toggle and "archived" in raw:
        result["archived"] = normalize_bool(raw.get("archived"))
    return result


def normalize_deadline(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    value = str(value).strip()
    if not value:
        return None
    try:
        parsed = dt.date.fromisoformat(value[:10])
        return parsed.isoformat()
    except ValueError:
        return value


def sanitize_color(value: Optional[str]) -> str:
    if not value:
        return DEFAULT_TASK_COLOR
    candidate = str(value).strip()
    if len(candidate) == 7 and candidate.startswith("#"):
        try:
            int(candidate[1:], 16)
            return candidate.lower()
        except ValueError:
            return DEFAULT_TASK_COLOR
    return DEFAULT_TASK_COLOR


def normalize_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).lower() in {"1", "true", "yes", "on"}


def decorate_task(task: Dict[str, Any]) -> Dict[str, Any]:
    enriched = dict(task)
    enriched.setdefault("description", "")
    enriched.setdefault("deadline", None)
    enriched.setdefault("color", DEFAULT_TASK_COLOR)
    enriched.setdefault("archived", False)
    enriched["deadline_display"] = human_deadline(enriched.get("deadline"))
    enriched["is_overdue"] = is_overdue(enriched.get("deadline"), enriched["archived"])
    return enriched


def human_deadline(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    try:
        parsed = dt.date.fromisoformat(str(value)[:10])
        return parsed.strftime("%b %d, %Y")
    except ValueError:
        return value


def is_overdue(deadline: Optional[str], archived: bool) -> bool:
    if not deadline or archived:
        return False
    try:
        parsed = dt.date.fromisoformat(str(deadline)[:10])
    except ValueError:
        return False
    return parsed < dt.date.today()


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
