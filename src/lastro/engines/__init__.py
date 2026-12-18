"""Adapters that turn a question into an EngineResponse."""

from lastro.engines.base import Engine
from lastro.engines.mock import MockEngine
from lastro.engines.openai import OpenAIEngine

REGISTRY: dict[str, type[Engine]] = {
    MockEngine.name: MockEngine,
    OpenAIEngine.name: OpenAIEngine,
}

__all__ = ["REGISTRY", "Engine", "MockEngine", "OpenAIEngine"]
