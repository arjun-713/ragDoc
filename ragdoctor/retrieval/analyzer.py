from difflib import SequenceMatcher

from ragdoctor.core.models import Chunk, Diagnosis, EvalQuestion, RetrievalResult
from ragdoctor.retrieval.bm25 import BM25Retriever

DEFAULT_TOP_K = 5
EVIDENCE_MATCH_THRESHOLD = 0.82


def analyze_retrieval(
    questions: list[EvalQuestion],
    chunks: list[Chunk],
    top_k: int = DEFAULT_TOP_K,
) -> tuple[dict, list[Diagnosis], list[RetrievalResult]]:
    retriever = BM25Retriever(chunks)
    all_results: list[RetrievalResult] = []
    diagnoses: list[Diagnosis] = []
    question_summaries: list[dict] = []

    for question in questions:
        ranked_results = retriever.search(question.id, question.question, top_k=max(top_k, 20))
        all_results.extend(ranked_results[:top_k])

        expected_chunk_id = _find_expected_evidence_chunk(question, chunks)
        rank = _rank_for_chunk(ranked_results, expected_chunk_id)

        question_summaries.append(
            {
                "question_id": question.id,
                "expected_evidence_in_corpus": expected_chunk_id is not None,
                "expected_evidence_rank": rank,
                "hit_at_k": rank is not None and rank <= top_k,
            }
        )
        diagnoses.extend(_diagnose_question(question, expected_chunk_id, rank, top_k))

    metrics = _retrieval_metrics(question_summaries, top_k)
    return metrics, diagnoses, all_results


def _find_expected_evidence_chunk(question: EvalQuestion, chunks: list[Chunk]) -> str | None:
    if not question.expected_evidence:
        return None

    expected = _normalize(question.expected_evidence)
    best_chunk_id: str | None = None
    best_score = 0.0

    for chunk in chunks:
        chunk_text = _normalize(chunk.text)
        if expected in chunk_text:
            return chunk.id

        score = SequenceMatcher(None, expected, chunk_text).ratio()
        if score > best_score:
            best_score = score
            best_chunk_id = chunk.id

    if best_score >= EVIDENCE_MATCH_THRESHOLD:
        return best_chunk_id
    return None


def _rank_for_chunk(results: list[RetrievalResult], chunk_id: str | None) -> int | None:
    if chunk_id is None:
        return None
    for result in results:
        if result.chunk_id == chunk_id:
            return result.rank
    return None


def _diagnose_question(
    question: EvalQuestion,
    expected_chunk_id: str | None,
    rank: int | None,
    top_k: int,
) -> list[Diagnosis]:
    if not question.expected_evidence:
        return []

    if expected_chunk_id is None:
        return [
            Diagnosis(
                question_id=question.id,
                issue_type="VERSION_DRIFT",
                severity="high",
                evidence=["Expected evidence was not found in the loaded corpus."],
                recommendation="Verify the eval set matches the indexed document version.",
            )
        ]

    if rank is None:
        return [
            Diagnosis(
                question_id=question.id,
                issue_type="RETRIEVAL_MISS",
                severity="high",
                evidence=[
                    f"Expected evidence exists in chunk {expected_chunk_id}.",
                    "BM25 did not retrieve that chunk in the top 20.",
                ],
                recommendation=(
                    "Check chunking, query wording, and whether the evidence is split away from "
                    "keywords."
                ),
            )
        ]

    if rank > top_k:
        return [
            Diagnosis(
                question_id=question.id,
                issue_type="LOW_RETRIEVAL_DEPTH",
                severity="medium",
                evidence=[
                    f"Expected evidence exists in chunk {expected_chunk_id}.",
                    f"BM25 ranked it #{rank}, outside top-{top_k}.",
                ],
                recommendation="Increase retrieval depth or add reranking before generation.",
            )
        ]

    return []


def _retrieval_metrics(question_summaries: list[dict], top_k: int) -> dict:
    if not question_summaries:
        return {
            "question_count": 0,
            f"hit_at_{top_k}": 0,
            "mrr": 0,
            "expected_evidence_found_in_corpus": 0,
            "retrieval_miss_count": 0,
        }

    hits = [summary for summary in question_summaries if summary["hit_at_k"]]
    reciprocal_ranks = [
        1 / summary["expected_evidence_rank"]
        for summary in question_summaries
        if summary["expected_evidence_rank"]
    ]

    return {
        "question_count": len(question_summaries),
        f"hit_at_{top_k}": round(len(hits) / len(question_summaries), 3),
        "mrr": round(sum(reciprocal_ranks) / len(question_summaries), 3),
        "expected_evidence_found_in_corpus": sum(
            1 for summary in question_summaries if summary["expected_evidence_in_corpus"]
        ),
        "retrieval_miss_count": sum(
            1
            for summary in question_summaries
            if summary["expected_evidence_in_corpus"] and not summary["hit_at_k"]
        ),
    }


def _normalize(text: str) -> str:
    return " ".join(text.lower().split())
