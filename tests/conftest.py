import pytest
import os, sys
# Ensure project root is importable
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if root not in sys.path:
    sys.path.insert(0, root)
from app import app as flask_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    # override data dir to tmp_path/data
    import app as appmod
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    tmp_file = data_dir / "tasks.jsonl"
    tmp_file.write_text("")
    appmod.DATA_DIR = str(data_dir)
    appmod.DATA_FILE = str(tmp_file)
    flask_app.config.update({"TESTING": True})
    with flask_app.test_client() as client:
        yield client
