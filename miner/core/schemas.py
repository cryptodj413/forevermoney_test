from __future__ import annotations

from typing import Any, Dict
from pydantic import BaseModel, Field, ConfigDict


class PredictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    strategy: str = Field(..., min_length=1, description="Name of the strategy to execute.")
    payload: Dict[str, Any] = Field(default_factory=dict, description="Arbitrary input for the selected strategy.")


class PredictResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    strategy: str = Field(..., description="Executed strategy name.")
    success: bool = Field(..., description="Whether the strategy executed successfully.")
    output: Dict[str, Any] = Field(default_factory=dict, description="Deterministic output defined by the strategy.")
    trace_id: str = Field(..., description="Deterministic request trace identifier.")
    ts: int = Field(..., description="Unix timestamp in seconds when response was generated.")


