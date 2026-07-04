from ragdoctor.chunking.analyzer import analyze_chunks, diagnose_chunks
from ragdoctor.core.analyzer import analyze_documents, summarize_issue_counts
from ragdoctor.core.models import Chunk, Document


def test_issue_counts_summarize_diagnosis_types() -> None:
    _, document_diagnoses = analyze_documents(
        [Document(id="empty", path="empty.txt", text="", metadata={})]
    )
    chunk_diagnoses = diagnose_chunks(
        analyze_chunks([Chunk(id="chunk#0", document_id="doc", text="tiny")])
    )

    counts = summarize_issue_counts(document_diagnoses + chunk_diagnoses)

    assert counts["DOCUMENT_EXTRACTION_FAILURE"] == 1
    assert counts["CHUNK_TOO_SMALL"] == 1
