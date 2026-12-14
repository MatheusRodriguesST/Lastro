"""Content-addressed cache for engine responses.

Paid API calls are the main cost of the benchmark, so every request is keyed by
everything that determines its output and is never sent twice.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


def request_key(engine: str, model: str, prompt: str, params: dict[str, Any]) -> str:
    """Stable SHA-256 key for a request. Parameter order does not matter."""
    payload = json.dumps(
        {"engine": engine, "model": model, "prompt": prompt, "params": params},
        sort_keys=True,
        ensure_ascii=False,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class ResponseCache:
    """Stores one JSON file per request key, sharded by the first two hex characters."""

    def __init__(self, root: Path) -> None:
        self.root = root

    def _path(self, key: str) -> Path:
        return self.root / key[:2] / f"{key}.json"

    def get(self, key: str) -> dict[str, Any] | None:
        path = self._path(key)
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def put(self, key: str, value: dict[str, Any]) -> None:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(path)  # atomic on POSIX: a crash never leaves a half-written entry
