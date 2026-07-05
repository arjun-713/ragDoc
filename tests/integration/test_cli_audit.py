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
    assert "Overall health" in result.output
    assert "Document quality" in result.output
    assert "Chunk quality" in result.output
    assert "Retrieval" in result.output
    assert "Diagnoses" in result.output
    assert "Recommendations" in result.output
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


def test_audit_command_reads_config_file() -> None:
    runner = CliRunner()

    result = runner.invoke(app, ["audit", "--config", "tests/fixtures/ragdoctor.yml"])

    assert result.exit_code == 0
    assert "RAGDoctor Report" in result.output
    assert "hit_at_5" in result.output
    assert "RAG run" in result.output


def test_audit_command_allows_cli_paths_to_override_config(tmp_path) -> None:
    runner = CliRunner()
    config_path = tmp_path / "ragdoctor.yml"
    config_path.write_text(
        "docs_path: missing-docs\nquestions_path: missing-questions.json\n",
        encoding="utf-8",
    )

    result = runner.invoke(
        app,
        [
            "audit",
            "tests/fixtures/docs",
            "--questions",
            "tests/fixtures/questions.json",
            "--config",
            str(config_path),
            "--chunk-size",
            "120",
            "--chunk-overlap",
            "20",
        ],
    )

    assert result.exit_code == 0
    assert "RAGDoctor Report" in result.output


def test_audit_command_reads_runs_file() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "audit",
            "tests/fixtures/docs",
            "--questions",
            "tests/fixtures/questions.json",
            "--runs",
            "tests/fixtures/runs.json",
        ],
    )

    assert result.exit_code == 0
    assert "RAG run" in result.output
    assert "actual_hit_at_5" in result.output


def test_audit_command_handles_missing_docs_path() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "audit",
            "tests/fixtures/missing-docs",
            "--questions",
            "tests/fixtures/questions.json",
        ],
    )

    assert result.exit_code != 0
    assert "Invalid value" in result.output


def test_audit_command_handles_invalid_questions_json(tmp_path) -> None:
    runner = CliRunner()
    questions_path = tmp_path / "questions.json"
    questions_path.write_text("{bad json", encoding="utf-8")

    result = runner.invoke(
        app,
        [
            "audit",
            "tests/fixtures/docs",
            "--questions",
            str(questions_path),
        ],
    )

    assert result.exit_code != 0


def test_audit_command_requires_docs_and_questions_without_config() -> None:
    runner = CliRunner()

    result = runner.invoke(app, ["audit"])

    assert result.exit_code != 0
    assert "docs_path is required" in result.output


def test_cli_module_main_callback_is_registered() -> None:
    assert app.registered_callback is not None
