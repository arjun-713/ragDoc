from ragdoctor.core.analyzer import analyze_documents
from ragdoctor.core.models import Document


def test_document_analyzer_detects_empty_noisy_and_duplicate_docs() -> None:
    documents = [
        Document(id="empty", path="empty.txt", text="", metadata={"source_file": "empty.txt"}),
        Document(id="a", path="a.txt", text="Refunds are available within seven days."),
        Document(id="b", path="b.txt", text="Refunds are available within seven days."),
        Document(id="noise", path="noise.txt", text="@@@@@ ##### $$$$$ !!!!!"),
    ]

    metrics, diagnoses = analyze_documents(documents)

    assert metrics["document_count"] == 4
    assert metrics["empty_document_count"] == 1
    assert metrics["duplicate_document_ratio"] > 0
    assert metrics["noisy_document_count"] == 1
    assert {diagnosis.issue_type for diagnosis in diagnoses} >= {
        "DOCUMENT_EXTRACTION_FAILURE",
        "MISSING_METADATA",
    }


def test_document_analyzer_reports_clean_documents_without_diagnoses() -> None:
    documents = [
        Document(
            id="refund",
            path="refund.md",
            text=(
                "Customers may request a refund within 7 days of purchase. "
                "Refund requests must include the order ID and checkout email."
            ),
            metadata={"source_file": "refund.md"},
        )
    ]

    metrics, diagnoses = analyze_documents(documents)

    assert metrics["metadata_coverage"] == 1
    assert metrics["noisy_document_count"] == 0
    assert diagnoses == []


def test_document_analyzer_handles_no_documents() -> None:
    metrics, diagnoses = analyze_documents([])

    assert metrics == {
        "document_count": 0,
        "empty_document_count": 0,
        "short_document_count": 0,
        "duplicate_document_ratio": 0,
        "noisy_document_count": 0,
        "average_document_chars": 0,
        "metadata_coverage": 0,
    }
    assert len(diagnoses) == 1
    assert diagnoses[0].issue_type == "MISSING_METADATA"
