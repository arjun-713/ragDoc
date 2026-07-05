from pathlib import Path

import pytest

from ragdoctor.core.models import AuditConfig
from ragdoctor.core.pipeline import run_audit


def test_audit_pipeline_runs_end_to_end_on_fixture_docs() -> None:
    report = run_audit(
        AuditConfig(
            docs_path=Path("tests/fixtures/docs"),
            questions_path=Path("tests/fixtures/questions.json"),
        )
    )

    assert report.overall_score < 100
    assert report.metrics["documents"]["document_count"] >= 5
    assert report.metrics["chunks"]["chunk_count"] >= 1
    assert report.metrics["retrieval"]["question_count"] == 1
    assert report.recommendations


def test_audit_pipeline_includes_actual_rag_run_metrics() -> None:
    report = run_audit(
        AuditConfig(
            docs_path=Path("tests/fixtures/docs"),
            questions_path=Path("tests/fixtures/questions.json"),
            runs_path=Path("tests/fixtures/runs.json"),
        )
    )

    assert report.metrics["rag_runs"]["actual_hit_at_5"] == 1
    assert any(result.retriever_name == "external" for result in report.retrieval_results)


def test_audit_pipeline_rejects_invalid_questions_json(tmp_path) -> None:
    questions_path = tmp_path / "questions.json"
    questions_path.write_text("{bad json", encoding="utf-8")

    with pytest.raises(ValueError):
        run_audit(
            AuditConfig(
                docs_path=Path("tests/fixtures/docs"),
                questions_path=questions_path,
            )
        )


def test_audit_pipeline_rejects_questions_json_object(tmp_path) -> None:
    questions_path = tmp_path / "questions.json"
    questions_path.write_text("{}", encoding="utf-8")

    with pytest.raises(ValueError, match="questions file must contain a JSON list"):
        run_audit(
            AuditConfig(
                docs_path=Path("tests/fixtures/docs"),
                questions_path=questions_path,
            )
        )
