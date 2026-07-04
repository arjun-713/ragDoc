import pytest

from ragdoctor.chunking.analyzer import (
    _ends_mid_sentence,
    _starts_mid_sentence,
    analyze_chunks,
    diagnose_chunks,
)
from ragdoctor.chunking.simple_chunker import SimpleChunker
from ragdoctor.core.models import Chunk, Document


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


@pytest.mark.parametrize(
    ("chunk_size", "overlap", "message"),
    [
        (0, 0, "chunk_size must be positive"),
        (100, -1, "overlap cannot be negative"),
        (100, 100, "overlap must be smaller than chunk_size"),
    ],
)
def test_simple_chunker_rejects_invalid_settings(
    chunk_size: int,
    overlap: int,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        SimpleChunker(chunk_size=chunk_size, overlap=overlap)


def test_simple_chunker_handles_empty_and_overlapping_documents() -> None:
    chunker = SimpleChunker(chunk_size=10, overlap=2)

    assert chunker.chunk_document(Document(id="empty", path="empty.md", text="")) == []

    chunks = chunker.chunk_document(
        Document(
            id="doc",
            path="doc.md",
            text="abcdefghijklmnopqrstuvwxyz",
            metadata={"source_file": "doc.md"},
        )
    )

    assert [chunk.start_char for chunk in chunks] == [0, 8, 16]
    assert chunks[-1].end_char == 26


def test_simple_chunker_skips_blank_chunk_windows() -> None:
    chunks = SimpleChunker(chunk_size=2, overlap=0).chunk_document(
        Document(id="doc", path="doc.md", text="a   b")
    )

    assert [chunk.text for chunk in chunks] == ["a", "b"]


def test_sentence_boundary_helpers_handle_blank_text() -> None:
    assert _starts_mid_sentence("   ") is False
    assert _ends_mid_sentence("   ") is False
