import json
import os
import uuid
from datetime import datetime
from flask import Flask, jsonify, render_template, request, redirect, url_for, send_from_directory

BASE_DIR = os.path.dirname(__file__)
DATA_FILE = os.path.join(BASE_DIR, "data", "tasks.jsonl")

app = Flask(__name__, static_folder="static", template_folder="templates")

# Utilities for JSONL storage
os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)


def read_tasks():
    tasks = []
    if not os.path.exists(DATA_FILE):
        return tasks
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                tasks.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    # ensure stable ordering by 'order' property
    tasks.sort(key=lambda t: t.get("order", 0))
    return tasks


def write_tasks(tasks):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        for t in tasks:
            json.dump(t, f)
            f.write("\n")


def find_task(tasks, task_id):
    for t in tasks:
        if t["id"] == task_id:
            return t
    return None


@app.route("/")
def index():
    tasks = read_tasks()
    unarchived = [t for t in tasks if not t.get("archived")]
    archived = [t for t in tasks if t.get("archived")]
    return render_template("index.html", tasks=unarchived, archived=archived)


@app.route("/task/<task_id>")
def task_detail(task_id):
    tasks = read_tasks()
    t = find_task(tasks, task_id)
    if not t:
        return render_template("404.html"), 404
    return render_template("task_detail.html", task=t)


@app.route("/api/tasks", methods=["GET", "POST"])
def api_tasks():
    if request.method == "GET":
        return jsonify(read_tasks())

    payload = request.get_json() or {}
    name = payload.get("name", "Untitled task").strip()
    if not name:
        return jsonify({"error": "name required"}), 400

    tasks = read_tasks()
    new_task = {
        "id": str(uuid.uuid4()),
        "name": name,
        "details": payload.get("details", ""),
        "deadline": payload.get("deadline", ""),
        "color": payload.get("color", "bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500"),
        "archived": False,
        "order": max([t.get("order", 0) for t in tasks], default=0) + 10,
        "created_at": datetime.utcnow().isoformat(),
    }
    tasks.append(new_task)
    write_tasks(tasks)
    return jsonify(new_task), 201


@app.route("/api/tasks/<task_id>", methods=["PATCH", "DELETE"])
def api_task(task_id):
    tasks = read_tasks()
    t = find_task(tasks, task_id)
    if not t:
        return jsonify({"error": "not found"}), 404

    if request.method == "DELETE":
        tasks = [x for x in tasks if x["id"] != task_id]
        write_tasks(tasks)
        return jsonify({"status": "deleted"})

    patch = request.get_json() or {}
    # allowed fields: name, details, deadline, archived, color, order
    for field in ("name", "details", "deadline", "archived", "color", "order"):
        if field in patch:
            t[field] = patch[field]
    write_tasks(tasks)
    return jsonify(t)


@app.route("/api/reorder", methods=["POST"])
def api_reorder():
    payload = request.get_json() or {}
    order = payload.get("order", [])
    if not isinstance(order, list):
        return jsonify({"error": "order must be list"}), 400

    tasks = read_tasks()
    # preserve only known task ids
    id_to_task = {t["id"]: t for t in tasks}
    next_order = 10
    for tid in order:
        if tid in id_to_task:
            id_to_task[tid]["order"] = next_order
            next_order += 10
    # any tasks not in order keep their relative order appended
    remaining = [t for t in tasks if t["id"] not in order]
    for t in remaining:
        t["order"] = next_order
        next_order += 10

    # write back
    write_tasks(list(id_to_task.values()) + remaining)
    return jsonify({"status": "ok"})


@app.route("/static/<path:filename>")
def static_files(filename):
    return send_from_directory(os.path.join(BASE_DIR, "static"), filename)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
