from __future__ import annotations

import json
from typing import Any, Dict

import requests
from pydantic import ValidationError

from validator.core.schemas import PredictRequest, PredictResponse


class MinerClient:
    def __init__(self, base_url: str, timeout_seconds: float = 10.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout_seconds

    def predict(self, request: PredictRequest) -> PredictResponse:
        url = f"{self.base_url}/predict"
        try:
            response = requests.post(url, json=request.model_dump(), timeout=self.timeout)
        except Exception as e:
            raise RuntimeError(f"Network error contacting miner: {str(e)}")
        if response.status_code != 200:
            # best effort to read json error
            try:
                detail = response.json().get("detail", response.text)
            except Exception:
                detail = response.text
            raise RuntimeError(f"Miner returned HTTP {response.status_code}: {detail}")
        try:
            data = response.json()
        except json.JSONDecodeError:
            raise RuntimeError("Miner returned non-JSON response.")
        try:
            return PredictResponse.model_validate(data)
        except ValidationError as ve:
            raise RuntimeError(f"Response schema validation failed: {ve}")


