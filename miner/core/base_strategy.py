from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseStrategy(ABC):
    """
    Base interface for Miner strategies.
    Implementations must define a unique `name` and a semantic `version`.
    """
    name: str = "base"
    version: str = "0.0.0"

    @abstractmethod
    def predict(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Produce a deterministic output given an input payload.
        """
        raise NotImplementedError


