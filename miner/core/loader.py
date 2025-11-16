from __future__ import annotations

import importlib
import inspect
import pkgutil
from typing import Dict, Type

from miner.core.base_strategy import BaseStrategy
import miner.strategies as strategies_pkg


def discover_strategies() -> Dict[str, Type[BaseStrategy]]:
    """
    Discover and return a mapping of strategy name -> Strategy class
    by scanning the `miner.strategies` package.
    """
    discovered: Dict[str, Type[BaseStrategy]] = {}
    for module_info in pkgutil.iter_modules(strategies_pkg.__path__):
        module_name = f"{strategies_pkg.__name__}.{module_info.name}"
        module = importlib.import_module(module_name)
        for _, obj in inspect.getmembers(module, inspect.isclass):
            if not issubclass(obj, BaseStrategy) or obj is BaseStrategy:
                continue
            if not getattr(obj, "name", None):
                continue
            discovered[obj.name] = obj
    return discovered


_STRATEGY_CACHE: Dict[str, Type[BaseStrategy]] = {}


def load_strategy(name: str) -> BaseStrategy:
    """
    Return an instance of the requested strategy by name.
    """
    global _STRATEGY_CACHE
    if not _STRATEGY_CACHE:
        _STRATEGY_CACHE = discover_strategies()
    if name not in _STRATEGY_CACHE:
        # refresh once in case new modules were added at runtime
        _STRATEGY_CACHE = discover_strategies()
    cls = _STRATEGY_CACHE.get(name)
    if cls is None:
        available = ", ".join(sorted(_STRATEGY_CACHE.keys())) or "<none>"
        raise ValueError(f"Unknown strategy '{name}'. Available: {available}")
    return cls()


