from pathlib import Path

import pytest

from ragdoctor.core.models import EvalQuestion, RagRun, RetrievedContext
from ragdoctor.retrieval.runs import analyze_rag_runs, load_rag_runs


def test_load_rag_runs_reads_json_list() -> None:
    runs = load_rag_runs(Path("tests/fixtures/runs.json"))

    assert runs[0].question_id == "q1"
    assert runs[0].retrieved_context[0].source == "refund_policy.md"


def test_load_rag_runs_rejects_json_object(tmp_path) -> None:
    runs_path = tmp_path / "runs.json"
    runs_path.write_text("{}", encoding="utf-8")

    with pytest.raises(ValueError, match="runs file must contain a JSON list"):
        load_rag_runs(runs_path)


def test_analyze_rag_runs_reports_actual_hit_and_results() -> None:
    questions = [
        EvalQuestion(
            id="q1",
            question="What is the refund period?",
            expected_sources=["refund_policy.md"],
            expected_evidence="Customers may request a refund within 7 days of purchase.",
        )
    ]
    runs = load_rag_runs(Path("tests/fixtures/runs.json"))

    metrics, diagnoses, results = analyze_rag_runs(questions, runs)

    assert metrics["actual_hit_at_5"] == 1
    assert metrics["actual_mrr"] == 1
    assert metrics["citation_mismatch_count"] == 0
    assert diagnoses == []
    assert results[0].retriever_name == "external"
    assert results[0].chunk_id == "refund_policy.md#0"


def test_analyze_rag_runs_uses_fuzzy_expected_evidence_match() -> None:
    questions = [
        EvalQuestion(
            id="q1",
            question="What is the refund period?",
            expected_evidence="Customers may request refund within 7 days",
        )
    ]
    runs = [
        RagRun(
            question_id="q1",
            retrieved_context=[
                RetrievedContext(text="Customers may request a refund within 7 days."),
                RetrievedContext(text="Unrelated pricing context."),
            ],
        )
    ]

    metrics, diagnoses, _ = analyze_rag_runs(questions, runs)

    assert metrics["actual_hit_at_5"] == 1
    assert diagnoses == []


def test_analyze_rag_runs_detects_retrieval_miss_and_citation_mismatch() -> None:
    questions = [
        EvalQuestion(
            id="q1",
            question="What is the refund period?",
            expected_sources=["refund_policy.md"],
            expected_evidence="Customers may request a refund within 7 days of purchase.",
        )
    ]
    runs = [
        RagRun(
            question_id="q1",
            answer="Refunds take 30 days.",
            retrieved_context=[
                RetrievedContext(
                    text="The pro plan costs 20 dollars per month.",
                    source="pricing.md",
                )
            ],
            citations=["pricing.md"],
        )
    ]

    metrics, diagnoses, _ = analyze_rag_runs(questions, runs)

    assert metrics["actual_hit_at_5"] == 0
    assert metrics["actual_retrieval_miss_count"] == 1
    assert {diagnosis.issue_type for diagnosis in diagnoses} == {
        "RETRIEVAL_MISS",
        "CITATION_MISMATCH",
    }


def test_analyze_rag_runs_detects_low_depth_and_empty_context_generation() -> None:
    questions = [
        EvalQuestion(
            id="q1",
            question="What is the refund period?",
            expected_evidence="Customers may request a refund within 7 days of purchase.",
        ),
        EvalQuestion(id="q2", question="What is pricing?"),
    ]
    runs = [
        RagRun(
            question_id="q1",
            retrieved_context=[
                RetrievedContext(
                    text="Customers may request a refund within 7 days of purchase.",
                    rank=8,
                )
            ],
        ),
        RagRun(question_id="q2", answer="Pricing is 20 dollars.", retrieved_context=[]),
    ]

    metrics, diagnoses, _ = analyze_rag_runs(questions, runs)

    assert metrics["actual_mrr"] == 0.062
    assert {diagnosis.issue_type for diagnosis in diagnoses} == {
        "LOW_RETRIEVAL_DEPTH",
        "GENERATION_UNGROUNDED",
    }


def test_analyze_rag_runs_handles_no_runs_and_missing_question_run() -> None:
    questions = [EvalQuestion(id="q1", question="What is the refund period?")]

    empty_metrics, empty_diagnoses, empty_results = analyze_rag_runs([], [])
    missing_metrics, missing_diagnoses, missing_results = analyze_rag_runs(questions, [])

    assert empty_metrics["run_count"] == 0
    assert empty_metrics["actual_hit_at_5"] == 0
    assert empty_diagnoses == []
    assert empty_results == []
    assert missing_metrics["questions_with_runs"] == 0
    assert missing_diagnoses == []
    assert missing_results == []
