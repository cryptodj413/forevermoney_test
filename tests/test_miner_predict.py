from __future__ import annotations

from fastapi.testclient import TestClient

from miner.server import app


def test_predict_echo_success() -> None:
	client = TestClient(app)
	payload = {"strategy": "echo", "payload": {"message": "hello subnet"}}
	resp = client.post("/predict", json=payload)
	assert resp.status_code == 200
	data = resp.json()
	assert data["strategy"] == "echo"
	assert data["success"] is True
	assert isinstance(data["trace_id"], str) and len(data["trace_id"]) > 0
	assert isinstance(data["ts"], int)
	assert data["output"]["message_upper"] == "HELLO SUBNET"
	assert data["output"]["char_count"] == len("hello subnet")


def test_predict_unknown_strategy() -> None:
	client = TestClient(app)
	payload = {"strategy": "unknown_strategy", "payload": {}}
	resp = client.post("/predict", json=payload)
	assert resp.status_code == 400
	data = resp.json()
	assert "Unknown strategy" in data["detail"]


