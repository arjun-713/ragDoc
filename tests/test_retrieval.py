from ragdoctor.core.models import Chunk, EvalQuestion
from ragdoctor.retrieval.analyzer import analyze_retrieval


def test_retrieval_analyzer_finds_expected_evidence_at_top_rank() -> None:
    chunks = [
        Chunk(
            id="refund.md#0",
            document_id="refund.md",
            text="Customers may request a refund within 7 days of purchase.",
            metadata={"source_file": "refund.md"},
        ),
        Chunk(
            id="pricing.md#0",
            document_id="pricing.md",
            text="The pro plan costs 20 dollars per month.",
            metadata={"source_file": "pricing.md"},
        ),
    ]
    questions = [
        EvalQuestion(
            id="q1",
            question="What is the refund period?",
            expected_evidence="Customers may request a refund within 7 days of purchase.",
        )
    ]

    metrics, diagnoses, results = analyze_retrieval(questions, chunks)

    assert metrics["hit_at_5"] == 1
    assert metrics["mrr"] == 1
    assert metrics["expected_evidence_found_in_corpus"] == 1
    assert diagnoses == []
    assert results[0].chunk_id == "refund.md#0"


def test_retrieval_analyzer_flags_missing_expected_evidence() -> None:
    chunks = [
        Chunk(
            id="pricing.md#0",
            document_id="pricing.md",
            text="The pro plan costs 20 dollars per month.",
            metadata={"source_file": "pricing.md"},
        )
    ]
    questions = [
        EvalQuestion(
            id="q1",
            question="What is the refund period?",
            expected_evidence="Customers may request a refund within 7 days of purchase.",
        )
    ]

    metrics, diagnoses, _ = analyze_retrieval(questions, chunks)

    assert metrics["hit_at_5"] == 0
    assert metrics["expected_evidence_found_in_corpus"] == 0
    assert diagnoses[0].issue_type == "VERSION_DRIFT"
