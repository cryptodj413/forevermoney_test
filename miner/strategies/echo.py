from __future__ import annotations

from typing import Any, Dict

from miner.core.base_strategy import BaseStrategy


class EchoStrategy(BaseStrategy):
    name = "echo"
    version = "1.0.0"

    def predict(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        message = str(payload.get("message", ""))
        message_upper = message.upper()
        char_count = len(message)
        words_count = len(message.split()) if message else 0
        return {
            "message_upper": message_upper,
            "char_count": char_count,
            "words_count": words_count,
            "version": self.version,
        }


