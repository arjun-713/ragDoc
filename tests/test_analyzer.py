from ragdoctor.chunking.analyzer import analyze_chunks, diagnose_chunks
from ragdoctor.core.analyzer import analyze_documents
from ragdoctor.core.models import Chunk, Document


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


def test_chunk_analyzer_detects_boundary_and_metadata_issues() -> None:
    chunks = [
        Chunk(
            id="a#0",
            document_id="a",
            text="this starts mid sentence and continues without a final boundary",
        ),
        Chunk(
            id="a#1",
            document_id="a",
            text="this starts mid sentence and continues without a final boundary",
        ),
    ]

    metrics = analyze_chunks(chunks)
    diagnoses = diagnose_chunks(metrics)

    assert metrics["duplicate_chunk_ratio"] == 0.5
    assert metrics["metadata_coverage"] == 0
    assert "CHUNK_BOUNDARY_SPLIT" in {diagnosis.issue_type for diagnosis in diagnoses}
    assert "MISSING_METADATA" in {diagnosis.issue_type for diagnosis in diagnoses}
