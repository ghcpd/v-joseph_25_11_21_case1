import json
import os
import tempfile
import pytest
from app import app, save_tasks, load_tasks


@pytest.fixture(autouse=True)
def clean_data(tmp_path, monkeypatch):
    # Use a temporary data file for tests
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    tmp_file = data_dir / "tasks.jsonl"
    tmp_file.write_text("")
    # patch app module data directory constants
    monkeypatch.setenv('PYTEST_TMP', str(tmp_path))
    # Update app globals
    import importlib
    import app as appmod
    appmod.DATA_DIR = str(data_dir)
    appmod.DATA_FILE = str(tmp_file)
    yield


def test_add_and_get_task(client):
    payload = {"name": "Test Task", "description": "A test task", "deadline": None, "color": "#ff0000"}
    r = client.post('/api/tasks', json=payload)
    assert r.status_code == 201
    t = r.get_json()
    assert t['name'] == 'Test Task'

    r2 = client.get('/api/tasks')
    tasks = r2.get_json()
    assert any(x['name'] == 'Test Task' for x in tasks)


def test_update_task(client):
    payload = {"name": "To update"}
    r = client.post('/api/tasks', json=payload)
    t = r.get_json()
    update = {"name": "Updated name", "description": "desc"}
    r2 = client.put(f"/api/tasks/{t['id']}", json=update)
    assert r2.status_code == 200
    updated = r2.get_json()
    assert updated['name'] == 'Updated name'


def test_archive_and_unarchive(client):
    payload = {"name": "To archive"}
    r = client.post('/api/tasks', json=payload)
    t = r.get_json()
    r2 = client.post(f"/api/tasks/{t['id']}/archive")
    assert r2.status_code == 200
    assert r2.get_json()['archived'] is True
    r3 = client.post(f"/api/tasks/{t['id']}/unarchive")
    assert r3.get_json()['archived'] is False


def test_delete(client):
    payload = {"name": "To delete"}
    r = client.post('/api/tasks', json=payload)
    t = r.get_json()
    r2 = client.delete(f"/api/tasks/{t['id']}")
    assert r2.status_code == 200
    r3 = client.get('/api/tasks')
    tasks = r3.get_json()
    assert all(x['id'] != t['id'] for x in tasks)


def test_reorder(client):
    # Add three tasks
    r1 = client.post('/api/tasks', json={"name": "A"})
    r2 = client.post('/api/tasks', json={"name": "B"})
    r3 = client.post('/api/tasks', json={"name": "C"})
    tasks = client.get('/api/tasks').get_json()
    ids = [t['id'] for t in tasks]
    # reverse order
    new_order = list(reversed(ids))
    rr = client.post('/api/tasks/reorder', json={"order": new_order})
    assert rr.status_code == 200
    result = rr.get_json()
    assert [t['id'] for t in result][:3] == new_order
