import math
import re
from collections import Counter

from ragdoctor.core.models import Chunk, RetrievalResult

TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9]+")
STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "for",
    "from",
    "how",
    "is",
    "of",
    "on",
    "or",
    "the",
    "to",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
}


class BM25Retriever:
    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75) -> None:
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.chunk_tokens = [_tokenize(chunk.text) for chunk in chunks]
        self.term_frequencies = [Counter(tokens) for tokens in self.chunk_tokens]
        self.document_frequency = _document_frequency(self.chunk_tokens)
        self.average_length = _average_length(self.chunk_tokens)

    def search(self, question_id: str, query: str, top_k: int = 10) -> list[RetrievalResult]:
        query_terms = _tokenize(query)
        scored = [
            (chunk, self._score(query_terms, index))
            for index, chunk in enumerate(self.chunks)
        ]
        ranked = sorted(scored, key=lambda item: item[1], reverse=True)

        return [
            RetrievalResult(
                question_id=question_id,
                retriever_name="bm25",
                chunk_id=chunk.id,
                rank=index,
                score=round(score, 4),
                chunk_text=chunk.text,
                metadata=chunk.metadata,
            )
            for index, (chunk, score) in enumerate(ranked[:top_k], start=1)
            if score > 0
        ]

    def _score(self, query_terms: list[str], chunk_index: int) -> float:
        score = 0.0
        frequencies = self.term_frequencies[chunk_index]
        chunk_length = len(self.chunk_tokens[chunk_index])
        if chunk_length == 0:
            return score

        for term in query_terms:
            term_frequency = frequencies.get(term, 0)
            if term_frequency == 0:
                continue

            idf = self._idf(term)
            numerator = term_frequency * (self.k1 + 1)
            denominator = term_frequency + self.k1 * (
                1 - self.b + self.b * chunk_length / self.average_length
            )
            score += idf * numerator / denominator

        return score

    def _idf(self, term: str) -> float:
        total_chunks = len(self.chunks)
        frequency = self.document_frequency.get(term, 0)
        return math.log(1 + (total_chunks - frequency + 0.5) / (frequency + 0.5))


def _tokenize(text: str) -> list[str]:
    return [token for token in TOKEN_PATTERN.findall(text.lower()) if token not in STOPWORDS]


def _document_frequency(tokenized_chunks: list[list[str]]) -> Counter[str]:
    frequency: Counter[str] = Counter()
    for tokens in tokenized_chunks:
        frequency.update(set(tokens))
    return frequency


def _average_length(tokenized_chunks: list[list[str]]) -> float:
    if not tokenized_chunks:
        return 1.0
    total_length = sum(len(tokens) for tokens in tokenized_chunks)
    return total_length / len(tokenized_chunks) or 1.0
