import os
import json
import tempfile

import pytest

from app import create_app


@pytest.fixture()
def client(tmp_path):
	data_file = tmp_path / "tasks.jsonl"
	os.environ["TASKS_FILE"] = str(data_file)
	app = create_app(str(data_file))
	app.config.update(TESTING=True)
	with app.test_client() as client:
		yield client


def create_task(client, title="Task", **kwargs):
	payload = {"title": title}
	payload.update(kwargs)
	res = client.post("/api/tasks", json=payload)
	assert res.status_code == 201
	return res.get_json()


def test_create_and_list_tasks(client):
	t1 = create_task(client, "Task 1")
	t2 = create_task(client, "Task 2")

	res = client.get("/api/tasks")
	assert res.status_code == 200
	data = res.get_json()
	assert len(data["active"]) == 2
	ids = [t["id"] for t in data["active"]]
	assert t1["id"] in ids and t2["id"] in ids


def test_update_task(client):
	t = create_task(client, "Old Title")
	res = client.put(f"/api/tasks/{t['id']}", json={"title": "New Title", "description": "Desc", "deadline": "2030-01-01T10:00"})
	assert res.status_code == 200
	updated = res.get_json()
	assert updated["title"] == "New Title"
	assert updated["description"] == "Desc"
	assert updated["deadline"] == "2030-01-01T10:00"


def test_archive_and_unarchive(client):
	t = create_task(client, "To Archive")
	res = client.post(f"/api/tasks/{t['id']}/archive")
	assert res.status_code == 200
	archived = res.get_json()
	assert archived["archived"] is True

	res = client.post(f"/api/tasks/{t['id']}/unarchive")
	assert res.status_code == 200
	unarchived = res.get_json()
	assert unarchived["archived"] is False


def test_reorder_tasks(client):
	t1 = create_task(client, "T1")
	t2 = create_task(client, "T2")
	t3 = create_task(client, "T3")

	# Move T3 to front
	res = client.post("/api/tasks/reorder", json={"ids": [t3["id"], t1["id"], t2["id"]], "archived": False})
	assert res.status_code == 200
	assert set(res.get_json()["updated"]) == {t1["id"], t2["id"], t3["id"]}

	res = client.get("/api/tasks")
	data = res.get_json()
	active = data["active"]
	assert [t["id"] for t in active] == [t3["id"], t1["id"], t2["id"]]


def test_delete_task(client):
	t = create_task(client, "Delete Me")
	res = client.delete(f"/api/tasks/{t['id']}")
	assert res.status_code == 200
	assert res.get_json()["deleted"] is True

	res = client.get(f"/api/tasks/{t['id']}")
	assert res.status_code == 404
