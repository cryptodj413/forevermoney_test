from __future__ import annotations

import time
import uuid
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from miner.core.loader import load_strategy
from miner.core.schemas import PredictRequest, PredictResponse


app = FastAPI(title="Minimal Miner Service", version="0.1.0")


@app.get("/health")
def health() -> Any:
    return {"status": "ok", "ts": int(time.time())}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest) -> Any:
    try:
        strategy = load_strategy(request.strategy)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        output = strategy.predict(request.payload)
        if not isinstance(output, dict):
            raise TypeError("Strategy returned non-dict output.")
    except Exception as e:
        # Expose minimal safe error message
        raise HTTPException(status_code=500, detail=f"Strategy error: {str(e)}")

    trace_id = uuid.uuid5(uuid.NAMESPACE_DNS, f"{request.strategy}:{request.payload}").hex
    response = PredictResponse(
        strategy=request.strategy,
        success=True,
        output=output,
        trace_id=trace_id,
        ts=int(time.time()),
    )
    return JSONResponse(status_code=200, content=response.model_dump())


# Entrypoint: uvicorn miner.server:app --host 0.0.0.0 --port 8000


