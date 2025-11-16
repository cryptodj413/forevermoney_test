## Minimal Subnet Framework

This repository provides a minimal, clean scaffold for a Bittensor-style subnet miner and validator following an SN98-inspired architecture. It focuses on structure, schema enforcement, dynamic strategy loading, and clean extension points - without implementing domain-specific logic.


### Schemas

- `PredictRequest`:
  - `strategy: str` - strategy name
  - `payload: dict` - arbitrary input payload
- `PredictResponse`:
  - `strategy: str`
  - `success: bool`
  - `output: dict`
  - `trace_id: str` - deterministic ID from request content
  - `ts: int` - response timestamp (seconds)

Both use Pydantic v2 and `extra="forbid"` for strict schema enforcement.

### Miner

- HTTP server (FastAPI) with:
  - `GET /health` - simple liveness
  - `POST /predict` - strict request validation, dynamic strategy resolution, deterministic response
- Strategy plugin system:
  - Implement `BaseStrategy` with `name`, `version`, and `predict()`
  - Drop files into `miner/strategies/` and the loader auto-discovers them

Run the miner:

```bash
pip install -r requirements.txt
uvicorn miner.server:app --host 0.0.0.0 --port 8000
```

Test directly:

```bash
curl -s -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"strategy":"echo","payload":{"message":"Hello Subnet"}}' | jq
```

### Validator

- CLI tool that:
  - Constructs a valid `PredictRequest`
  - Calls the miner endpoint with robust error handling
  - Validates the response strictly against `PredictResponse`
  - Prints a concise report

Run the validator CLI:

```bash
python -m validator.cli predict --url http://localhost:8000 --strategy echo --message "Hello Subnet"
```

Expected output (example):

```
Miner response validated
strategy: echo
success:  True
trace_id: 2bc9... (deterministic)
ts:       1731690000
output:
  - message_upper: HELLO SUBNET
  - char_count: 12
  - words_count: 2
  - version: 1.0.0
```

### Extending with New Strategies

1. Create a new file in `miner/strategies/` (e.g., `my_strategy.py`).
2. Implement a class inheriting `BaseStrategy`:

```python
from typing import Any, Dict
from miner.core.base_strategy import BaseStrategy

class MyStrategy(BaseStrategy):
    name = "my_strategy"
    version = "0.1.0"

    def predict(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        # Deterministic logic here
        return {"result": 42}
```

3. Call it via the CLI:

```bash
python -m validator.cli predict --url http://localhost:8000 --strategy my_strategy
```

### Tests

Run the test suite:

```bash
pip install -r requirements.txt
pytest -q
```

### Docker

Build and run via compose:

```bash
docker compose up --build -d
docker compose logs -f validator
```

This launches:

- `miner` on port 8000
- `validator` one-shot CLI calling the miner (`predict --url http://miner:8000 --strategy echo`)