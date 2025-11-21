import json
import os
import uuid
from datetime import datetime
from flask import Flask, jsonify, request, render_template, abort, send_from_directory

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DATA_FILE = os.path.join(DATA_DIR, "tasks.jsonl")

app = Flask(__name__)


def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8"):
            pass


def load_tasks():
    ensure_data_dir()
    tasks = []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            tasks.append(obj)
    # sort by position
    tasks.sort(key=lambda t: t.get("position", 0))
    return tasks


def save_tasks(tasks):
    ensure_data_dir()
    # Write to a temp file then replace to be safer
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for t in tasks:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    os.replace(tmp, DATA_FILE)


def find_task(tasks, id):
    for i, t in enumerate(tasks):
        if t["id"] == id:
            return i, t
    return None, None


@app.route("/")
def index():
    tasks = load_tasks()
    return render_template("index.html", tasks=tasks)


@app.route("/task/<id>")
def task_detail(id):
    tasks = load_tasks()
    idx, t = find_task(tasks, id)
    if t is None:
        abort(404)
    return render_template("task_detail.html", task=t)


@app.route("/api/tasks", methods=["GET"])
def api_get_tasks():
    tasks = load_tasks()
    return jsonify(tasks)


@app.route("/api/tasks", methods=["POST"])
def api_add_task():
    payload = request.get_json(force=True)
    name = payload.get("name")
    if not name:
        return jsonify({"error": "name is required"}), 400
    tasks = load_tasks()
    tid = str(uuid.uuid4())
    position = (tasks[-1]["position"] + 1) if tasks else 1
    t = {
        "id": tid,
        "name": name,
        "description": payload.get("description", ""),
        "deadline": payload.get("deadline"),
        "color": payload.get("color") or "#60a5fa",
        "archived": False,
        "position": position,
        "created_at": datetime.utcnow().isoformat() + "Z",
    }
    tasks.append(t)
    save_tasks(tasks)
    return jsonify(t), 201


@app.route("/api/tasks/<id>", methods=["PUT"])
def api_update_task(id):
    payload = request.get_json(force=True)
    tasks = load_tasks()
    idx, t = find_task(tasks, id)
    if t is None:
        return jsonify({"error": "not found"}), 404
    t["name"] = payload.get("name", t["name"])
    t["description"] = payload.get("description", t.get("description", ""))
    t["deadline"] = payload.get("deadline", t.get("deadline"))
    t["color"] = payload.get("color", t.get("color", "#60a5fa"))
    if "archived" in payload:
        t["archived"] = bool(payload["archived"])
    tasks[idx] = t
    save_tasks(tasks)
    return jsonify(t)


@app.route("/api/tasks/<id>", methods=["DELETE"])
def api_delete_task(id):
    tasks = load_tasks()
    idx, t = find_task(tasks, id)
    if t is None:
        return jsonify({"error": "not found"}), 404
    tasks.pop(idx)
    save_tasks(tasks)
    return jsonify({"deleted": id})


@app.route("/api/tasks/<id>/archive", methods=["POST"])
def api_archive_task(id):
    tasks = load_tasks()
    idx, t = find_task(tasks, id)
    if t is None:
        return jsonify({"error": "not found"}), 404
    t["archived"] = True
    tasks[idx] = t
    save_tasks(tasks)
    return jsonify(t)


@app.route("/api/tasks/<id>/unarchive", methods=["POST"])
def api_unarchive_task(id):
    tasks = load_tasks()
    idx, t = find_task(tasks, id)
    if t is None:
        return jsonify({"error": "not found"}), 404
    t["archived"] = False
    tasks[idx] = t
    save_tasks(tasks)
    return jsonify(t)


@app.route("/api/tasks/reorder", methods=["POST"])
def api_reorder_tasks():
    payload = request.get_json(force=True)
    order = payload.get("order", [])
    if not isinstance(order, list):
        return jsonify({"error": "order must be a list of ids"}), 400
    tasks = load_tasks()
    mapping = {t["id"]: t for t in tasks}
    new_tasks = []
    position = 1
    for tid in order:
        if tid in mapping:
            t = mapping[tid]
            t["position"] = position
            new_tasks.append(t)
            position += 1
    # Append any tasks not in the provided list, keep their current order
    for t in tasks:
        if t["id"] not in mapping or t["id"] not in order:
            t["position"] = position
            new_tasks.append(t)
            position += 1
    save_tasks(new_tasks)
    return jsonify(new_tasks)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
