"""Adapters that turn a question into an EngineResponse."""

from lastro.engines.base import Engine
from lastro.engines.mock import MockEngine

REGISTRY: dict[str, type[Engine]] = {MockEngine.name: MockEngine}

__all__ = ["REGISTRY", "Engine", "MockEngine"]
