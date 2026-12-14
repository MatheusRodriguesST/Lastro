from pathlib import Path

from typer.testing import CliRunner

from lastro.cli import app
from lastro.schema import EngineResponse

REPO_LANGS = Path(__file__).parent.parent / "langs"
runner = CliRunner()


def test_langs_lists_bundled_packs() -> None:
    result = runner.invoke(app, ["langs", "--langs-dir", str(REPO_LANGS)])
    assert result.exit_code == 0
    assert "pt\t" in result.output


def test_run_with_mock_engine_writes_valid_responses(tmp_path: Path) -> None:
    args = ["run", "--engine", "mock", "--lang", "es", "--limit", "2"]
    args += ["--langs-dir", str(REPO_LANGS), "--out", str(tmp_path)]
    result = runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    lines = (tmp_path / "mock-es.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    responses = [EngineResponse.model_validate_json(line) for line in lines]
    assert all(r.engine == "mock" and r.cost_usd == 0 for r in responses)


def test_run_rejects_unknown_engine() -> None:
    result = runner.invoke(app, ["run", "--engine", "nope", "--lang", "pt"])
    assert result.exit_code != 0
