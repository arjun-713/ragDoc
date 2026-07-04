from ragdoctor.chunking.analyzer import analyze_chunks, diagnose_chunks
from ragdoctor.core.models import Chunk


def test_chunk_analyzer_detects_boundary_duplicate_and_metadata_issues() -> None:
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


def test_chunk_analyzer_detects_very_small_chunks() -> None:
    chunks = [
        Chunk(
            id="a#0",
            document_id="a",
            text="Tiny.",
            metadata={"source_file": "a.md"},
        )
    ]

    diagnoses = diagnose_chunks(analyze_chunks(chunks))

    assert diagnoses[0].issue_type == "CHUNK_TOO_SMALL"


def test_chunk_analyzer_detects_very_large_chunks() -> None:
    chunks = [
        Chunk(
            id="a#0",
            document_id="a",
            text="Refund policy. " * 400,
            metadata={"source_file": "a.md"},
        )
    ]

    diagnoses = diagnose_chunks(analyze_chunks(chunks))

    assert diagnoses[0].issue_type == "CHUNK_TOO_LARGE"


def test_chunk_analyzer_detects_no_chunks() -> None:
    diagnoses = diagnose_chunks(analyze_chunks([]))

    assert diagnoses[0].issue_type == "DOCUMENT_EXTRACTION_FAILURE"
