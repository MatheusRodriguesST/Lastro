from pathlib import Path

import pytest

from lastro import langs

REPO_LANGS = Path(__file__).parent.parent / "langs"


def test_bundled_packs_load() -> None:
    assert {"en", "es", "pt"} <= set(langs.available(REPO_LANGS))
    for code in langs.available(REPO_LANGS):
        assert langs.load_questions(REPO_LANGS, code)


def test_bundled_packs_are_parallel() -> None:
    """Every language must cover the same parallel_ids, or cross-language comparison breaks."""
    ids = {
        code: {q.parallel_id for q in langs.load_questions(REPO_LANGS, code)}
        for code in langs.available(REPO_LANGS)
    }
    assert len(set(map(frozenset, ids.values()))) == 1, ids


def test_pack_with_wrong_language_tag_is_rejected(tmp_path: Path) -> None:
    (tmp_path / "es").mkdir()
    (tmp_path / "es" / "questions.jsonl").write_text(
        '{"id": "x", "parallel_id": "p", "lang": "pt", "text": "Oi?", '
        '"topic": "t", "locality": "global"}\n',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="expected 'es'"):
        langs.load_questions(tmp_path, "es")
