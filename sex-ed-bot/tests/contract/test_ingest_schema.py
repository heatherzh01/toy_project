from fastapi.testclient import TestClient
import importlib
import tempfile

app = importlib.import_module("server").app
client = TestClient(app)


def test_ingest_accepts_paths():
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=True) as f:
        f.write("hello world")
        f.flush()
        r = client.post("/ingest", json={"paths": [f.name]})
        assert r.status_code == 200
        assert r.json()["ingested"] >= 1
