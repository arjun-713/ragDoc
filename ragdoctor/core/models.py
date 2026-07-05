from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class AuditConfig(BaseModel):
    docs_path: Path
    questions_path: Path
    runs_path: Path | None = None
    chunk_size: int = 800
    chunk_overlap: int = 100


class Document(BaseModel):
    id: str
    path: str
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class Chunk(BaseModel):
    id: str
    document_id: str
    text: str
    start_char: int | None = None
    end_char: int | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class EvalQuestion(BaseModel):
    id: str
    question: str
    expected_answer: str | None = None
    expected_sources: list[str] = Field(default_factory=list)
    expected_evidence: str | None = None


class Diagnosis(BaseModel):
    question_id: str | None = None
    issue_type: str
    severity: str
    evidence: list[str] = Field(default_factory=list)
    recommendation: str


class RetrievalResult(BaseModel):
    question_id: str
    retriever_name: str
    chunk_id: str
    rank: int
    score: float
    chunk_text: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class RetrievedContext(BaseModel):
    text: str
    chunk_id: str | None = None
    source: str | None = None
    rank: int | None = None
    score: float | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class RagRun(BaseModel):
    question_id: str
    answer: str | None = None
    retrieved_context: list[RetrievedContext] = Field(default_factory=list)
    citations: list[str] = Field(default_factory=list)


class AuditReport(BaseModel):
    overall_score: float
    documents: list[Document] = Field(default_factory=list)
    chunks: list[Chunk] = Field(default_factory=list)
    questions: list[EvalQuestion] = Field(default_factory=list)
    retrieval_results: list[RetrievalResult] = Field(default_factory=list)
    diagnoses: list[Diagnosis] = Field(default_factory=list)
    metrics: dict[str, Any] = Field(default_factory=dict)
    recommendations: list[str] = Field(default_factory=list)
