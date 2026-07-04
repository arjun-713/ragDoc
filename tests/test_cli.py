from typer.testing import CliRunner

from ragdoctor.cli import app


def test_audit_command_prints_basic_report() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "audit",
            "tests/fixtures/docs",
            "--questions",
            "tests/fixtures/questions.json",
        ],
    )

    assert result.exit_code == 0
    assert "RAGDoctor Report" in result.output
    assert "Documents loaded" in result.output
    assert "Chunks created" in result.output
    assert "Document statistics" in result.output
    assert "Retrieval statistics" in result.output
    assert "hit_at_5" in result.output
    assert "chunk_count" in result.output


def test_audit_command_writes_json_report(tmp_path) -> None:
    runner = CliRunner()
    output_path = tmp_path / "report.json"

    result = runner.invoke(
        app,
        [
            "audit",
            "tests/fixtures/docs",
            "--questions",
            "tests/fixtures/questions.json",
            "--output",
            str(output_path),
        ],
    )

    assert result.exit_code == 0
    assert output_path.exists()
    assert "JSON report written" in result.output
    assert '"overall_score"' in output_path.read_text(encoding="utf-8")
