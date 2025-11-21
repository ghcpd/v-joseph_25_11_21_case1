import os
import json
import tempfile
import shutil
import importlib

import pytest

# import the app module in a way we can override the DATA_FILE
import app as app_module

@pytest.fixture(autouse=True)
def tmp_data_file(tmp_path, monkeypatch):
    # create temporary data directory and file
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    data_file = data_dir / "tasks.jsonl"
    # start with two tasks
    t1 = {"id":"t-1","name":"Alpha","details":"first","deadline":"2027-01-01","color":"bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500","archived":False,"order":10}
    t2 = {"id":"t-2","name":"Beta","details":"second","deadline":"","color":"bg-gradient-to-r from-green-400 to-emerald-500","archived":True,"order":20}
    data_file.write_text(json.dumps(t1)+"\n"+json.dumps(t2)+"\n")

    # monkeypatch DATA_FILE in module
    monkeypatch.setattr(app_module, 'DATA_FILE', str(data_file))
    yield


def test_read_tasks():
    tasks = app_module.read_tasks()
    assert isinstance(tasks, list)
    assert len(tasks) == 2


def test_api_get_tasks(client):
    r = client.get('/api/tasks')
    assert r.status_code == 200
    data = r.json
    assert any(t['name']=='Alpha' for t in data)


def test_create_task(client):
    payload = { 'name': 'New task', 'details': 'created by test' }
    r = client.post('/api/tasks', json=payload)
    assert r.status_code == 201
    body = r.get_json()
    assert body['name'] == 'New task'


def test_patch_task(client):
    tasks = app_module.read_tasks()
    tid = tasks[0]['id']
    r = client.patch(f'/api/tasks/{tid}', json={'name':'Updated'})
    assert r.status_code == 200
    data = r.get_json()
    assert data['name'] == 'Updated'


def test_delete_task(client):
    tasks = app_module.read_tasks()
    tid = tasks[0]['id']
    r = client.delete(f'/api/tasks/{tid}')
    assert r.status_code == 200
    # ensure removed
    tasks2 = app_module.read_tasks()
    assert all(t['id'] != tid for t in tasks2)

def test_reorder_endpoint(client):
    # create 3 new tasks to reorder
    created = []
    for i in range(3):
        r = client.post('/api/tasks', json={'name':f't{i+1}'})
        assert r.status_code == 201
        created.append(r.get_json()['id'])

    # send new order reversed
    r = client.post('/api/reorder', json={'order': list(reversed(created))})
    assert r.status_code == 200

    all_tasks = client.get('/api/tasks').get_json()
    ids = [t['id'] for t in all_tasks if t['id'] in created]
    assert ids == list(reversed(created))


@pytest.fixture
def client():
    app = app_module.app
    app.testing = True
    with app.test_client() as c:
        yield c
