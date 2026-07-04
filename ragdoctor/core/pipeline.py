import json

from ragdoctor.chunking.analyzer import analyze_chunks
from ragdoctor.chunking.simple_chunker import SimpleChunker
from ragdoctor.core.models import AuditConfig, AuditReport, EvalQuestion
from ragdoctor.loaders import load_documents


def run_audit(config: AuditConfig) -> AuditReport:
    documents = load_documents(config.docs_path)
    questions = _load_questions(config)
    chunker = SimpleChunker(chunk_size=config.chunk_size, overlap=config.chunk_overlap)
    chunks = chunker.chunk_documents(documents)
    chunk_metrics = analyze_chunks(chunks)

    score = _score_from_metrics(chunk_metrics)
    recommendations = _recommend_from_metrics(chunk_metrics)

    return AuditReport(
        overall_score=score,
        documents=documents,
        chunks=chunks,
        questions=questions,
        metrics={"chunks": chunk_metrics},
        recommendations=recommendations,
    )


def _load_questions(config: AuditConfig) -> list[EvalQuestion]:
    raw_questions = json.loads(config.questions_path.read_text(encoding="utf-8"))
    if not isinstance(raw_questions, list):
        raise ValueError("questions file must contain a JSON list")
    return [EvalQuestion.model_validate(question) for question in raw_questions]


def _score_from_metrics(metrics: dict[str, float | int]) -> float:
    score = 100.0
    if metrics["empty_chunk_count"]:
        score -= 20
    if metrics["average_chunk_chars"] > 5000:
        score -= 15
    if metrics["duplicate_chunk_ratio"] > 0:
        score -= min(25, metrics["duplicate_chunk_ratio"] * 100)
    return max(0.0, round(score, 1))


def _recommend_from_metrics(metrics: dict[str, float | int]) -> list[str]:
    recommendations: list[str] = []
    if metrics["average_chunk_chars"] > 5000:
        recommendations.append("Reduce chunk size before adding retrieval experiments.")
    if metrics["duplicate_chunk_ratio"] > 0:
        recommendations.append("Remove or deduplicate repeated chunks before indexing.")
    if metrics["metadata_coverage"] < 1:
        recommendations.append("Keep source metadata on every chunk.")
    if not recommendations:
        recommendations.append("Next step: add BM25 retrieval benchmarking.")
    return recommendations
