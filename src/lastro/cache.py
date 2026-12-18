"""Content-addressed cache for engine responses.

Reuse completed responses during sequential reruns.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, TextIO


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
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None

    def put(self, key: str, value: dict[str, Any]) -> None:
        path = self._path(key)
        with atomic_text(path) as file:
            json.dump(value, file, ensure_ascii=False, indent=2)


@contextmanager
def atomic_text(path: Path) -> Iterator[TextIO]:
    """Replace a text file only after the complete new contents have been written."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = None
    try:
        with NamedTemporaryFile(dir=path.parent, encoding="utf-8", mode="w", delete=False) as file:
            tmp_path = Path(file.name)
            yield file
        tmp_path.replace(path)
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)
