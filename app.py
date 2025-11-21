from flask import Flask, render_template, jsonify, request, redirect, url_for, abort
from datetime import datetime
import json
import uuid
import os

app = Flask(__name__)
DATA_FILE = os.path.join(os.path.dirname(__file__), "tasks.jsonl")

# Utility functions

def load_tasks():
    tasks = []
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    tasks.append(json.loads(line))
                except Exception:
                    continue
    return tasks


def save_tasks(tasks):
    with open(DATA_FILE, "w", encoding="utf-8") as fh:
        for t in tasks:
            fh.write(json.dumps(t, ensure_ascii=False) + "\n")


def find_task(task_id):
    for t in load_tasks():
        if t.get("id") == task_id:
            return t
    return None


@app.route("/")
def index():
    tasks = load_tasks()
    return render_template("index.html", tasks=tasks)


@app.route("/task/<task_id>")
def task_detail(task_id):
    t = find_task(task_id)
    if not t:
        abort(404)
    return render_template("task_detail.html", task=t)


@app.route("/api/tasks", methods=["GET"])
def api_list_tasks():
    return jsonify(load_tasks())


@app.route("/api/tasks", methods=["POST"])
def api_add_task():
    payload = request.get_json(force=True)
    if not payload or not payload.get("name"):
        return jsonify({"error": "name required"}), 400
    new_task = {
        "id": str(uuid.uuid4()),
        "name": payload.get("name"),
        "deadline": payload.get("deadline"),
        "color": payload.get("color", "#60A5FA"),
        "archived": False,
        "order": payload.get("order", 0),
        "notes": payload.get("notes", "")
    }
    tasks = load_tasks()
    tasks.append(new_task)
    save_tasks(tasks)
    return jsonify(new_task), 201


@app.route("/api/tasks/<task_id>", methods=["PUT"])
def api_update_task(task_id):
    payload = request.get_json(force=True)
    tasks = load_tasks()
    for i, t in enumerate(tasks):
        if t.get("id") == task_id:
            t.update({
                "name": payload.get("name", t.get("name")),
                "deadline": payload.get("deadline", t.get("deadline")),
                "color": payload.get("color", t.get("color")),
                "archived": payload.get("archived", t.get("archived")),
                "notes": payload.get("notes", t.get("notes")),
                "order": payload.get("order", t.get("order", i))
            })
            tasks[i] = t
            save_tasks(tasks)
            return jsonify(t)
    return jsonify({"error": "not found"}), 404


@app.route("/api/tasks/<task_id>", methods=["DELETE"])
def api_delete_task(task_id):
    tasks = load_tasks()
    new_tasks = [t for t in tasks if t.get("id") != task_id]
    if len(new_tasks) == len(tasks):
        return jsonify({"error": "not found"}), 404
    save_tasks(new_tasks)
    return jsonify({"ok": True})


@app.route("/api/tasks/reorder", methods=["POST"])
def api_reorder():
    # expects {"order": [id1, id2, id3,...]}
    payload = request.get_json(force=True)
    if not payload or "order" not in payload:
        return jsonify({"error": "order required"}), 400
    order_list = payload["order"]
    tasks = load_tasks()
    id_to_task = {t["id"]: t for t in tasks}
    new_tasks = []
    for idx, tid in enumerate(order_list):
        if tid in id_to_task:
            task = id_to_task[tid]
            task["order"] = idx
            new_tasks.append(task)
    # preserve missing tasks (append to end)
    for t in tasks:
        if t["id"] not in order_list:
            t["order"] = len(new_tasks)
            new_tasks.append(t)
    save_tasks(new_tasks)
    return jsonify({"ok": True})


if __name__ == "__main__":
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    app.run(host="0.0.0.0", port=5000, debug=True)
