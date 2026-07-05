import json

from ragdoctor.chunking.analyzer import analyze_chunks, diagnose_chunks
from ragdoctor.chunking.simple_chunker import SimpleChunker
from ragdoctor.core.analyzer import analyze_documents, summarize_issue_counts
from ragdoctor.core.models import AuditConfig, AuditReport, EvalQuestion
from ragdoctor.loaders import load_documents
from ragdoctor.retrieval.analyzer import analyze_retrieval
from ragdoctor.retrieval.runs import analyze_rag_runs, load_rag_runs


def run_audit(config: AuditConfig) -> AuditReport:
    documents = load_documents(config.docs_path)
    questions = _load_questions(config)
    chunker = SimpleChunker(chunk_size=config.chunk_size, overlap=config.chunk_overlap)
    chunks = chunker.chunk_documents(documents)
    document_metrics, document_diagnoses = analyze_documents(documents)
    chunk_metrics = analyze_chunks(chunks)
    chunk_diagnoses = diagnose_chunks(chunk_metrics)
    retrieval_metrics, retrieval_diagnoses, retrieval_results = analyze_retrieval(questions, chunks)
    rag_run_metrics, rag_run_diagnoses, rag_run_results = _analyze_optional_runs(config, questions)
    diagnoses = document_diagnoses + chunk_diagnoses + retrieval_diagnoses + rag_run_diagnoses

    score = _score_from_diagnoses(diagnoses)
    recommendations = _recommend_from_diagnoses(diagnoses)
    metrics = {
        "documents": document_metrics,
        "chunks": chunk_metrics,
        "retrieval": retrieval_metrics,
        "issue_counts": summarize_issue_counts(diagnoses),
    }
    if rag_run_metrics:
        metrics["rag_runs"] = rag_run_metrics

    return AuditReport(
        overall_score=score,
        documents=documents,
        chunks=chunks,
        questions=questions,
        retrieval_results=retrieval_results + rag_run_results,
        diagnoses=diagnoses,
        metrics=metrics,
        recommendations=recommendations,
    )


def run_inspect_docs(config: AuditConfig) -> AuditReport:
    documents = load_documents(config.docs_path)
    chunker = SimpleChunker(chunk_size=config.chunk_size, overlap=config.chunk_overlap)
    chunks = chunker.chunk_documents(documents)
    document_metrics, document_diagnoses = analyze_documents(documents)
    chunk_metrics = analyze_chunks(chunks)
    chunk_diagnoses = diagnose_chunks(chunk_metrics)
    diagnoses = document_diagnoses + chunk_diagnoses

    score = _score_from_diagnoses(diagnoses)
    recommendations = _recommend_from_diagnoses(diagnoses)

    return AuditReport(
        overall_score=score,
        documents=documents,
        chunks=chunks,
        diagnoses=diagnoses,
        metrics={
            "documents": document_metrics,
            "chunks": chunk_metrics,
            "issue_counts": summarize_issue_counts(diagnoses),
        },
        recommendations=recommendations,
    )


def _load_questions(config: AuditConfig) -> list[EvalQuestion]:
    raw_questions = json.loads(config.questions_path.read_text(encoding="utf-8"))
    if not isinstance(raw_questions, list):
        raise ValueError("questions file must contain a JSON list")
    return [EvalQuestion.model_validate(question) for question in raw_questions]


def _analyze_optional_runs(
    config: AuditConfig,
    questions: list[EvalQuestion],
) -> tuple[dict, list, list]:
    if config.runs_path is None:
        return {}, [], []
    runs = load_rag_runs(config.runs_path)
    return analyze_rag_runs(questions, runs)


def _score_from_diagnoses(diagnoses: list) -> float:
    score = 100.0
    severity_penalties = {"high": 25, "medium": 12, "low": 6}
    for diagnosis in diagnoses:
        score -= severity_penalties.get(diagnosis.severity, 8)
    return max(0.0, round(score, 1))


def _recommend_from_diagnoses(diagnoses: list) -> list[str]:
    recommendations: list[str] = []
    for diagnosis in diagnoses:
        if diagnosis.recommendation not in recommendations:
            recommendations.append(diagnosis.recommendation)
    if not recommendations:
        recommendations.append("Next step: add PDF loading and heading-aware chunking.")
    return recommendations
