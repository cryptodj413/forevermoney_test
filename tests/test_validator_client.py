from __future__ import annotations

from typing import Any, Dict

import pytest

from validator.core.client import MinerClient
from validator.core.schemas import PredictRequest, PredictResponse


class _FakeResponse:
	def __init__(self, status_code: int, json_data: Dict[str, Any] | None = None, text: str = "") -> None:
		self.status_code = status_code
		self._json_data = json_data
		self.text = text

	def json(self) -> Dict[str, Any]:
		if self._json_data is None:
			raise ValueError("No JSON")
		return self._json_data


def test_client_success(monkeypatch: pytest.MonkeyPatch) -> None:
	def _fake_post(url: str, json: Dict[str, Any], timeout: float):
		return _FakeResponse(
			200,
			{
				"strategy": json["strategy"],
				"success": True,
				"output": {"message_upper": "X"},
				"trace_id": "abc",
				"ts": 123,
			},
		)

	import requests
	monkeypatch.setattr(requests, "post", _fake_post)
	client = MinerClient("http://fake")
	req = PredictRequest(strategy="echo", payload={"message": "x"})
	resp = client.predict(req)
	assert isinstance(resp, PredictResponse)
	assert resp.success is True
	assert resp.strategy == "echo"


def test_client_http_error(monkeypatch: pytest.MonkeyPatch) -> None:
	def _fake_post(url: str, json: Dict[str, Any], timeout: float):
		return _FakeResponse(500, text="boom")

	import requests
	monkeypatch.setattr(requests, "post", _fake_post)
	client = MinerClient("http://fake")
	req = PredictRequest(strategy="echo", payload={})
	with pytest.raises(RuntimeError) as ei:
		client.predict(req)
	assert "HTTP 500" in str(ei.value)


def test_client_schema_error(monkeypatch: pytest.MonkeyPatch) -> None:
	def _fake_post(url: str, json: Dict[str, Any], timeout: float):
		# Missing required fields -> trigger schema error
		return _FakeResponse(200, {"ok": True})

	import requests
	monkeypatch.setattr(requests, "post", _fake_post)
	client = MinerClient("http://fake")
	req = PredictRequest(strategy="echo", payload={})
	with pytest.raises(RuntimeError) as ei:
		client.predict(req)
	assert "schema validation failed" in str(ei.value).lower()


