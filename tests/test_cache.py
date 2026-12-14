from pathlib import Path

from lastro.cache import ResponseCache, request_key


def test_key_ignores_parameter_order() -> None:
    a = request_key("e", "m", "q", {"temperature": 0, "top_p": 1})
    b = request_key("e", "m", "q", {"top_p": 1, "temperature": 0})
    assert a == b


def test_key_changes_with_any_input() -> None:
    base = request_key("e", "m", "q", {"temperature": 0})
    assert base != request_key("e2", "m", "q", {"temperature": 0})
    assert base != request_key("e", "m2", "q", {"temperature": 0})
    assert base != request_key("e", "m", "q2", {"temperature": 0})
    assert base != request_key("e", "m", "q", {"temperature": 1})


def test_cache_miss_then_hit(tmp_path: Path) -> None:
    cache = ResponseCache(tmp_path)
    key = request_key("e", "m", "pergunta com acento", {})
    assert cache.get(key) is None
    cache.put(key, {"answer": "resposta"})
    assert cache.get(key) == {"answer": "resposta"}
