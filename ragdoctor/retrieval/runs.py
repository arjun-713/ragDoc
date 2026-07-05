import json
from difflib import SequenceMatcher
from pathlib import Path

from ragdoctor.core.models import Diagnosis, EvalQuestion, RagRun, RetrievalResult

RUN_TOP_K = 5
EVIDENCE_MATCH_THRESHOLD = 0.82


def load_rag_runs(path: Path) -> list[RagRun]:
    raw_runs = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw_runs, list):
        raise ValueError("runs file must contain a JSON list")
    return [RagRun.model_validate(run) for run in raw_runs]


def analyze_rag_runs(
    questions: list[EvalQuestion],
    runs: list[RagRun],
    top_k: int = RUN_TOP_K,
) -> tuple[dict, list[Diagnosis], list[RetrievalResult]]:
    runs_by_question = {run.question_id: run for run in runs}
    diagnoses: list[Diagnosis] = []
    retrieval_results: list[RetrievalResult] = []
    summaries: list[dict] = []

    for question in questions:
        run = runs_by_question.get(question.id)
        if run is None:
            summaries.append({"question_id": question.id, "has_run": False})
            continue

        retrieval_results.extend(_to_retrieval_results(question.id, run, top_k))
        evidence_rank = _expected_evidence_rank(question, run)
        citation_mismatch = _has_citation_mismatch(question, run)
        summaries.append(
            {
                "question_id": question.id,
                "has_run": True,
                "expected_evidence_rank": evidence_rank,
                "hit_at_k": evidence_rank is not None and evidence_rank <= top_k,
                "citation_mismatch": citation_mismatch,
            }
        )
        diagnoses.extend(_diagnose_run(question, run, evidence_rank, citation_mismatch, top_k))

    return _run_metrics(summaries, top_k), diagnoses, retrieval_results


def _to_retrieval_results(
    question_id: str,
    run: RagRun,
    top_k: int,
) -> list[RetrievalResult]:
    results: list[RetrievalResult] = []
    for index, context in enumerate(run.retrieved_context[:top_k], start=1):
        rank = context.rank or index
        results.append(
            RetrievalResult(
                question_id=question_id,
                retriever_name="external",
                chunk_id=context.chunk_id or f"{question_id}#external#{rank}",
                rank=rank,
                score=context.score or 0,
                chunk_text=context.text,
                metadata={
                    "source": context.source,
                    **context.metadata,
                },
            )
        )
    return results


def _expected_evidence_rank(question: EvalQuestion, run: RagRun) -> int | None:
    if not question.expected_evidence:
        return None
    expected = _normalize(question.expected_evidence)
    best_rank: int | None = None
    best_score = 0.0

    for index, context in enumerate(run.retrieved_context, start=1):
        context_text = _normalize(context.text)
        if expected in context_text:
            return context.rank or index
        score = SequenceMatcher(None, expected, context_text).ratio()
        if score > best_score:
            best_score = score
            best_rank = context.rank or index

    if best_score >= EVIDENCE_MATCH_THRESHOLD:
        return best_rank
    return None


def _has_citation_mismatch(question: EvalQuestion, run: RagRun) -> bool:
    if not question.expected_sources or not run.citations:
        return False
    expected_sources = set(question.expected_sources)
    return expected_sources.isdisjoint(run.citations)


def _diagnose_run(
    question: EvalQuestion,
    run: RagRun,
    evidence_rank: int | None,
    citation_mismatch: bool,
    top_k: int,
) -> list[Diagnosis]:
    diagnoses: list[Diagnosis] = []
    if question.expected_evidence and evidence_rank is None:
        diagnoses.append(
            Diagnosis(
                question_id=question.id,
                issue_type="RETRIEVAL_MISS",
                severity="high",
                evidence=["Actual retriever did not return the expected evidence."],
                recommendation="Inspect the app retriever configuration before tuning generation.",
            )
        )
    elif evidence_rank and evidence_rank > top_k:
        diagnoses.append(
            Diagnosis(
                question_id=question.id,
                issue_type="LOW_RETRIEVAL_DEPTH",
                severity="medium",
                evidence=[f"Actual retriever ranked expected evidence #{evidence_rank}."],
                recommendation="Increase retrieval depth or rerank more candidates.",
            )
        )

    if run.answer and not run.retrieved_context:
        diagnoses.append(
            Diagnosis(
                question_id=question.id,
                issue_type="GENERATION_UNGROUNDED",
                severity="high",
                evidence=["The run has an answer but no retrieved context."],
                recommendation=(
                    "Log retrieved context and block generation when retrieval is empty."
                ),
            )
        )

    if citation_mismatch:
        diagnoses.append(
            Diagnosis(
                question_id=question.id,
                issue_type="CITATION_MISMATCH",
                severity="medium",
                evidence=["Run citations do not include any expected source."],
                recommendation=(
                    "Verify citation mapping between retrieved chunks and final answers."
                ),
            )
        )

    return diagnoses


def _run_metrics(summaries: list[dict], top_k: int) -> dict:
    if not summaries:
        return {
            "run_count": 0,
            "questions_with_runs": 0,
            f"actual_hit_at_{top_k}": 0,
            "actual_mrr": 0,
            "actual_retrieval_miss_count": 0,
            "citation_mismatch_count": 0,
        }

    runs = [summary for summary in summaries if summary.get("has_run")]
    hits = [summary for summary in runs if summary.get("hit_at_k")]
    reciprocal_ranks = [
        1 / summary["expected_evidence_rank"]
        for summary in runs
        if summary.get("expected_evidence_rank")
    ]

    return {
        "run_count": len(runs),
        "questions_with_runs": len(runs),
        f"actual_hit_at_{top_k}": round(len(hits) / len(runs), 3) if runs else 0,
        "actual_mrr": round(sum(reciprocal_ranks) / len(runs), 3) if runs else 0,
        "actual_retrieval_miss_count": sum(1 for summary in runs if not summary.get("hit_at_k")),
        "citation_mismatch_count": sum(1 for summary in runs if summary.get("citation_mismatch")),
    }


def _normalize(text: str) -> str:
    return " ".join(text.lower().split())
