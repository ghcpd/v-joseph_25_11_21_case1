import pytest

from app import TaskStore, create_app, DEFAULT_TASK_COLOR


def sample_payload(name="Test Task", **overrides):
    payload = {
        "name": name,
        "description": overrides.get("description", ""),
        "deadline": overrides.get("deadline"),
        "color": overrides.get("color", DEFAULT_TASK_COLOR),
        "archived": overrides.get("archived", False),
        "created_at": overrides.get("created_at", "2024-01-01T00:00:00Z"),
    }
    return payload


def test_taskstore_crud_cycle(tmp_path):
    store = TaskStore(tmp_path / "tasks.jsonl")
    first = store.add(sample_payload("One"))
    second = store.add(sample_payload("Two", color="#ff0000"))
    assert first["order"] == 0
    assert second["order"] == 1

    updated = store.update(first["id"], {"archived": True, "name": "Uno"})
    assert updated["archived"] is True
    assert updated["name"] == "Uno"

    ordered = store.reorder([second["id"], first["id"]])
    assert [task["id"] for task in ordered][:2] == [second["id"], first["id"]]

    assert store.delete(first["id"]) is True
    assert store.delete("missing") is False

    with pytest.raises(KeyError):
        store.reorder(["missing-id"])


@pytest.fixture()
def client(tmp_path):
    app = create_app({"TESTING": True, "TASKS_DATA_FILE": tmp_path / "tasks.jsonl"})
    return app.test_client()


def test_api_flow(client):
    resp = client.post("/tasks", json={"name": "Ship feature", "description": "Do the thing", "color": "#0ea5e9"})
    assert resp.status_code == 201
    task = resp.get_json()
    task_id = task["id"]

    detail = client.get(f"/tasks/{task_id}")
    assert detail.status_code == 200
    assert detail.get_json()["name"] == "Ship feature"

    archive = client.put(f"/tasks/{task_id}", json={"archived": True})
    assert archive.status_code == 200
    assert archive.get_json()["archived"] is True

    reorder = client.post("/tasks/reorder", json={"order": [task_id]})
    assert reorder.status_code == 200

    delete = client.delete(f"/tasks/{task_id}")
    assert delete.status_code == 204
