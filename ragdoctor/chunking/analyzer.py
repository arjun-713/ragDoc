from statistics import median

from ragdoctor.core.models import Chunk


def analyze_chunks(chunks: list[Chunk]) -> dict[str, float | int]:
    if not chunks:
        return {
            "chunk_count": 0,
            "average_chunk_chars": 0,
            "median_chunk_chars": 0,
            "p95_chunk_chars": 0,
            "empty_chunk_count": 0,
            "duplicate_chunk_ratio": 0,
            "metadata_coverage": 0,
        }

    lengths = [len(chunk.text) for chunk in chunks]
    normalized_texts = [_normalize(chunk.text) for chunk in chunks]
    duplicate_count = len(normalized_texts) - len(set(normalized_texts))
    metadata_count = sum(1 for chunk in chunks if chunk.metadata.get("source_file"))

    return {
        "chunk_count": len(chunks),
        "average_chunk_chars": round(sum(lengths) / len(lengths), 1),
        "median_chunk_chars": float(median(lengths)),
        "p95_chunk_chars": float(_percentile(lengths, 95)),
        "empty_chunk_count": sum(1 for length in lengths if length == 0),
        "duplicate_chunk_ratio": round(duplicate_count / len(chunks), 3),
        "metadata_coverage": round(metadata_count / len(chunks), 3),
    }


def _normalize(text: str) -> str:
    return " ".join(text.lower().split())


def _percentile(values: list[int], percentile: int) -> int:
    ordered = sorted(values)
    index = min(len(ordered) - 1, round((percentile / 100) * (len(ordered) - 1)))
    return ordered[index]

