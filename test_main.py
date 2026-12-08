
from collections import deque

from fastapi.testclient import TestClient

from app.main import app
from app import dependencies

client = TestClient(app)


def test_basic_division():
    r = client.post("/calculate", json={"expr": "30/4"})
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert abs(data["result"] - 7.5) < 1e-9


def test_percent_subtraction():
    r = client.post("/calculate", json={"expr": "100 - 6%"})
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert abs(data["result"] - 94.0) < 1e-9


def test_standalone_percent():
    r = client.post("/calculate", json={"expr": "6%"})
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert abs(data["result"] - 0.06) < 1e-9


def test_invalid_expr_returns_ok_false():
    r = client.post("/calculate", json={"expr": "2**(3"})
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is False
    assert "error" in data and data["error"] != ""


def test_operator_precedence():
    r = client.post("/calculate", json={"expr": "2 + 3 * 4"})
    assert r.status_code == 200
    assert r.json() == {
        "ok": True,
        "expr": "2 + 3 * 4",
        "result": 14,
        "error": ""
    }


def test_missing_expression_returns_validation_error():
    r = client.post("/calculate", json={})
    assert r.status_code == 422
    assert r.json()["detail"][0]["loc"] == ["body", "expr"]


def test_history_records_only_successes_and_can_be_cleared(monkeypatch):
    monkeypatch.setattr(
    dependencies,
    "history",
    deque(maxlen=dependencies.HISTORY_MAX)
    )
   

    assert client.post("/calculate", json={"expr": "2 + 3"}).json()["ok"] is True
    assert client.post("/calculate", json={"expr": "1 / 0"}).json()["ok"] is False

    r = client.get("/history")
    assert r.status_code == 200
    entry, = r.json()
    assert entry["expr"] == "2 + 3"
    assert entry["result"] == 5
    assert entry["timestamp"]

    r = client.delete("/history")
    assert r.status_code == 200
    assert r.json() == {"ok": True}
    assert client.get("/history").json() == []
