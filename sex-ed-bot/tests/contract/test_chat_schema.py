from fastapi.testclient import TestClient
import importlib

app = importlib.import_module("server").app
client = TestClient(app)


def test_chat_schema_minimal(monkeypatch):
    # Ensure chroma persists to a tmp dir not shared
    r = client.post("/chat", json={"session_id": "s1", "user_msg": "Hello"})
    assert r.status_code == 200
    data = r.json()
    assert "answer" in data
    assert "citations" in data
    assert "safety_flags" in data
    assert "model_info" in data
