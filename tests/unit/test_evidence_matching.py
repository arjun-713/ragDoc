from ragdoctor.core.models import Chunk, EvalQuestion
from ragdoctor.retrieval.analyzer import _rank_for_chunk, analyze_retrieval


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


def test_retrieval_analyzer_flags_expected_evidence_not_retrieved() -> None:
    chunks = [
        Chunk(
            id="refund.md#0",
            document_id="refund.md",
            text="Customers may request reimbursement within seven days of purchase.",
        )
    ]
    questions = [
        EvalQuestion(
            id="q1",
            question="cancellation window",
            expected_evidence="Customers may request reimbursement within seven days of purchase.",
        )
    ]

    metrics, diagnoses, _ = analyze_retrieval(questions, chunks)

    assert metrics["retrieval_miss_count"] == 1
    assert diagnoses[0].issue_type == "RETRIEVAL_MISS"


def test_retrieval_analyzer_flags_expected_evidence_below_top_k() -> None:
    chunks = [
        Chunk(
            id=f"distractor#{index}",
            document_id="distractor",
            text="refund policy period deadline process " * 3,
        )
        for index in range(6)
    ]
    chunks.append(
        Chunk(
            id="refund.md#0",
            document_id="refund.md",
            text="The refund is available within 7 days of purchase.",
        )
    )
    questions = [
        EvalQuestion(
            id="q1",
            question="refund policy period deadline process",
            expected_evidence="The refund is available within 7 days of purchase.",
        )
    ]

    metrics, diagnoses, _ = analyze_retrieval(questions, chunks, top_k=5)

    assert metrics["hit_at_5"] == 0
    assert metrics["retrieval_miss_count"] == 1
    assert diagnoses[0].issue_type == "LOW_RETRIEVAL_DEPTH"


def test_retrieval_analyzer_skips_questions_without_expected_evidence() -> None:
    chunks = [
        Chunk(
            id="refund.md#0",
            document_id="refund.md",
            text="Customers may request a refund within 7 days of purchase.",
        )
    ]
    questions = [EvalQuestion(id="q1", question="What is the refund period?")]

    metrics, diagnoses, results = analyze_retrieval(questions, chunks)

    assert metrics["question_count"] == 1
    assert metrics["expected_evidence_found_in_corpus"] == 0
    assert diagnoses == []
    assert results


def test_retrieval_analyzer_handles_no_questions() -> None:
    metrics, diagnoses, results = analyze_retrieval([], [])

    assert metrics == {
        "question_count": 0,
        "hit_at_5": 0,
        "mrr": 0,
        "expected_evidence_found_in_corpus": 0,
        "retrieval_miss_count": 0,
    }
    assert diagnoses == []
    assert results == []


def test_rank_for_chunk_returns_none_when_chunk_is_absent() -> None:
    assert _rank_for_chunk([], "missing") is None


def test_retrieval_analyzer_uses_fuzzy_expected_evidence_match() -> None:
    chunks = [
        Chunk(
            id="refund.md#0",
            document_id="refund.md",
            text="Customers may request a refund within 7 days.",
        )
    ]
    questions = [
        EvalQuestion(
            id="q1",
            question="refund",
            expected_evidence="Customers may request refund within 7 days",
        )
    ]

    metrics, diagnoses, _ = analyze_retrieval(questions, chunks)

    assert metrics["expected_evidence_found_in_corpus"] == 1
    assert diagnoses == []
