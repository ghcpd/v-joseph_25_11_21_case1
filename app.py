import os
import json
import uuid
import threading
from datetime import datetime

from flask import Flask, request, jsonify, render_template


DATA_FILE = os.environ.get(
    "TASKS_FILE", os.path.join(os.path.dirname(__file__), "data", "tasks.jsonl")
)


def create_app(data_file: str = DATA_FILE):
    app = Flask(__name__)
    store = TaskStore(data_file)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/api/health")
    def health():
        return jsonify({"status": "ok"})

    @app.route("/api/tasks", methods=["GET", "POST"])
    def tasks():
        if request.method == "GET":
            include_archived = request.args.get("include_archived", "true").lower() != "false"
            tasks = store.list(include_archived=include_archived)
            # sort by order
            tasks_sorted = sorted(tasks, key=lambda t: (t.get("archived", False), t.get("order", 0)))
            active = [t for t in tasks_sorted if not t.get("archived", False)]
            archived = [t for t in tasks_sorted if t.get("archived", False)]
            return jsonify({"active": active, "archived": archived})

        # POST
        data = request.get_json(force=True, silent=True) or {}
        title = (data.get("title") or "").strip()
        if not title:
            return jsonify({"error": "title is required"}), 400
        try:
            task = store.create(data)
            return jsonify(task), 201
        except Exception as e:  # pragma: no cover
            return jsonify({"error": str(e)}), 500

    @app.route("/api/tasks/<task_id>", methods=["GET", "PUT", "DELETE"])
    def task_detail(task_id):
        task = store.get(task_id)
        if not task:
            return jsonify({"error": "not found"}), 404

        if request.method == "GET":
            return jsonify(task)

        if request.method == "DELETE":
            deleted = store.delete(task_id)
            return jsonify({"deleted": bool(deleted)})

        # PUT
        data = request.get_json(force=True, silent=True) or {}
        # if title provided, ensure not empty
        if "title" in data and (data.get("title") or "").strip() == "":
            return jsonify({"error": "title cannot be empty"}), 400
        task = store.update(task_id, data)
        if not task:
            return jsonify({"error": "not found"}), 404
        return jsonify(task)

    @app.route("/api/tasks/<task_id>/archive", methods=["POST"])
    def archive_task(task_id):
        task = store.archive(task_id)
        if not task:
            return jsonify({"error": "not found"}), 404
        return jsonify(task)

    @app.route("/api/tasks/<task_id>/unarchive", methods=["POST"])
    def unarchive_task(task_id):
        task = store.unarchive(task_id)
        if not task:
            return jsonify({"error": "not found"}), 404
        return jsonify(task)

    @app.route("/api/tasks/reorder", methods=["POST"])
    def reorder_tasks():
        data = request.get_json(force=True, silent=True) or {}
        ids = data.get("ids")
        archived = bool(data.get("archived", False))
        if not isinstance(ids, list) or not ids:
            return jsonify({"error": "ids must be a non-empty list"}), 400
        updated = store.reorder(ids, archived=archived)
        return jsonify({"updated": updated})

    return app


class TaskStore:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.lock = threading.Lock()
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        if not os.path.exists(self.file_path):
            open(self.file_path, "a").close()

    def _load_tasks(self):
        tasks = []
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        tasks.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        except FileNotFoundError:
            return []
        return tasks

    def _save_tasks(self, tasks):
        tmp_path = self.file_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            for task in tasks:
                f.write(json.dumps(task) + "\n")
        os.replace(tmp_path, self.file_path)

    def list(self, include_archived=True):
        tasks = self._load_tasks()
        if not include_archived:
            tasks = [t for t in tasks if not t.get("archived", False)]
        return tasks

    def _next_order(self, tasks, archived: bool):
        orders = [t.get("order", 0) for t in tasks if bool(t.get("archived", False)) == archived]
        return max(orders) + 1 if orders else 1

    def create(self, data):
        with self.lock:
            tasks = self._load_tasks()
            now = datetime.utcnow().isoformat() + "Z"
            new_task = {
                "id": str(uuid.uuid4()),
                "title": (data.get("title") or "").strip(),
                "description": data.get("description", "") or "",
                "deadline": data.get("deadline") or None,
                "color": data.get("color") or "#0ea5e9",
                "archived": False,
                "order": self._next_order(tasks, archived=False),
                "created_at": now,
                "updated_at": now,
            }
            tasks.append(new_task)
            self._save_tasks(tasks)
            return new_task

    def get(self, task_id: str):
        tasks = self._load_tasks()
        for t in tasks:
            if t.get("id") == task_id:
                return t
        return None

    def update(self, task_id: str, data):
        with self.lock:
            tasks = self._load_tasks()
            now = datetime.utcnow().isoformat() + "Z"
            updated_task = None
            for t in tasks:
                if t.get("id") == task_id:
                    if "title" in data:
                        t["title"] = (data.get("title") or "").strip()
                    if "description" in data:
                        t["description"] = data.get("description", "") or ""
                    if "deadline" in data:
                        val = data.get("deadline")
                        t["deadline"] = val or None
                    if "color" in data:
                        t["color"] = data.get("color") or "#0ea5e9"
                    t["updated_at"] = now
                    updated_task = t
                    break
            if not updated_task:
                return None
            self._save_tasks(tasks)
            return updated_task

    def delete(self, task_id: str):
        with self.lock:
            tasks = self._load_tasks()
            remained = [t for t in tasks if t.get("id") != task_id]
            deleted = len(remained) != len(tasks)
            if deleted:
                self._save_tasks(remained)
            return deleted

    def archive(self, task_id: str):
        with self.lock:
            tasks = self._load_tasks()
            archived_task = None
            for t in tasks:
                if t.get("id") == task_id:
                    t["archived"] = True
                    t["order"] = self._next_order(tasks, archived=True)
                    t["updated_at"] = datetime.utcnow().isoformat() + "Z"
                    archived_task = t
                    break
            if not archived_task:
                return None
            self._save_tasks(tasks)
            return archived_task

    def unarchive(self, task_id: str):
        with self.lock:
            tasks = self._load_tasks()
            unarchived_task = None
            for t in tasks:
                if t.get("id") == task_id:
                    t["archived"] = False
                    t["order"] = self._next_order(tasks, archived=False)
                    t["updated_at"] = datetime.utcnow().isoformat() + "Z"
                    unarchived_task = t
                    break
            if not unarchived_task:
                return None
            self._save_tasks(tasks)
            return unarchived_task

    def reorder(self, ids, archived: bool = False):
        with self.lock:
            tasks = self._load_tasks()
            id_to_task = {t.get("id"): t for t in tasks if bool(t.get("archived", False)) == archived}
            updated = []
            order = 1
            for tid in ids:
                task = id_to_task.get(tid)
                if task:
                    task["order"] = order
                    task["updated_at"] = datetime.utcnow().isoformat() + "Z"
                    updated.append(tid)
                    order += 1
            # Keep other tasks' orders as-is
            self._save_tasks(tasks)
            return updated


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
