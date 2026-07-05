from pathlib import Path

from typer.testing import CliRunner

from ragdoctor.cli import app
from ragdoctor.core.models import AuditConfig
from ragdoctor.core.pipeline import run_inspect_docs


def test_inspect_docs_pipeline_skips_questions_and_retrieval() -> None:
    report = run_inspect_docs(
        AuditConfig(
            docs_path=Path("tests/fixtures/docs"),
            questions_path=Path(""),
        )
    )

    assert report.questions == []
    assert report.retrieval_results == []
    assert "retrieval" not in report.metrics
    assert report.metrics["documents"]["document_count"] >= 5
    assert report.metrics["chunks"]["chunk_count"] >= 1
    assert report.diagnoses


def test_inspect_docs_command_prints_document_report() -> None:
    runner = CliRunner()

    result = runner.invoke(app, ["inspect-docs", "tests/fixtures/docs"])

    assert result.exit_code == 0
    assert "RAGDoctor Document Inspection" in result.output
    assert "Document quality" in result.output
    assert "Chunk quality" in result.output
    assert "Retrieval" not in result.output
    assert "Recommendations" in result.output


def test_inspect_docs_command_writes_json_report(tmp_path) -> None:
    runner = CliRunner()
    output_path = tmp_path / "inspect.json"

    result = runner.invoke(
        app,
        [
            "inspect-docs",
            "tests/fixtures/docs",
            "--output",
            str(output_path),
        ],
    )

    assert result.exit_code == 0
    assert output_path.exists()
    assert "JSON report written" in result.output
    payload = output_path.read_text(encoding="utf-8")
    assert '"documents"' in payload
    assert '"retrieval"' not in payload


def test_inspect_docs_command_reads_config_file() -> None:
    runner = CliRunner()

    result = runner.invoke(app, ["inspect-docs", "--config", "tests/fixtures/ragdoctor.yml"])

    assert result.exit_code == 0
    assert "RAGDoctor Document Inspection" in result.output
    assert "Retrieval" not in result.output


def test_inspect_docs_command_requires_docs_without_config() -> None:
    runner = CliRunner()

    result = runner.invoke(app, ["inspect-docs"])

    assert result.exit_code != 0
    assert "docs_path is required" in result.output


def test_inspect_docs_command_handles_missing_docs_path() -> None:
    runner = CliRunner()

    result = runner.invoke(app, ["inspect-docs", "tests/fixtures/missing-docs"])

    assert result.exit_code != 0
    assert "Invalid value" in result.output
