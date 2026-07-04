from ragdoctor.core.models import Chunk
from ragdoctor.retrieval.bm25 import BM25Retriever


def test_bm25_finds_correct_evidence_chunk() -> None:
    chunks = [
        Chunk(
            id="pricing#0",
            document_id="pricing",
            text="The pro plan costs 20 dollars per month.",
        ),
        Chunk(
            id="refund#0",
            document_id="refund",
            text="Customers may request a refund within 7 days of purchase.",
        ),
    ]

    results = BM25Retriever(chunks).search("q1", "refund period", top_k=2)

    assert results[0].chunk_id == "refund#0"
    assert results[0].rank == 1
    assert results[0].score > 0
