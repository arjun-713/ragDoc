from statistics import median

from ragdoctor.core.models import Chunk, Diagnosis

SMALL_CHUNK_CHARS = 120
LARGE_CHUNK_CHARS = 4000
HIGH_VARIANCE_RATIO = 3.0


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
            "starts_mid_sentence_ratio": 0,
            "ends_mid_sentence_ratio": 0,
        }

    lengths = [len(chunk.text) for chunk in chunks]
    normalized_texts = [_normalize(chunk.text) for chunk in chunks]
    duplicate_count = len(normalized_texts) - len(set(normalized_texts))
    metadata_count = sum(1 for chunk in chunks if chunk.metadata.get("source_file"))
    starts_mid_sentence = sum(1 for chunk in chunks if _starts_mid_sentence(chunk.text))
    ends_mid_sentence = sum(1 for chunk in chunks if _ends_mid_sentence(chunk.text))

    return {
        "chunk_count": len(chunks),
        "average_chunk_chars": round(sum(lengths) / len(lengths), 1),
        "median_chunk_chars": float(median(lengths)),
        "p95_chunk_chars": float(_percentile(lengths, 95)),
        "empty_chunk_count": sum(1 for length in lengths if length == 0),
        "duplicate_chunk_ratio": round(duplicate_count / len(chunks), 3),
        "metadata_coverage": round(metadata_count / len(chunks), 3),
        "starts_mid_sentence_ratio": round(starts_mid_sentence / len(chunks), 3),
        "ends_mid_sentence_ratio": round(ends_mid_sentence / len(chunks), 3),
    }


def diagnose_chunks(metrics: dict[str, float | int]) -> list[Diagnosis]:
    diagnoses: list[Diagnosis] = []

    if metrics["chunk_count"] == 0:
        return [
            Diagnosis(
                issue_type="DOCUMENT_EXTRACTION_FAILURE",
                severity="high",
                evidence=["No chunks were created from the loaded documents."],
                recommendation="Check document loading and extraction before retrieval analysis.",
            )
        ]

    if metrics["average_chunk_chars"] > LARGE_CHUNK_CHARS:
        diagnoses.append(
            Diagnosis(
                issue_type="CHUNK_TOO_LARGE",
                severity="medium",
                evidence=[
                    f"Average chunk size is {metrics['average_chunk_chars']} characters.",
                    f"p95 chunk size is {metrics['p95_chunk_chars']} characters.",
                ],
                recommendation="Try smaller chunks and heading-aware splitting.",
            )
        )

    if metrics["average_chunk_chars"] < SMALL_CHUNK_CHARS:
        diagnoses.append(
            Diagnosis(
                issue_type="CHUNK_TOO_SMALL",
                severity="low",
                evidence=[f"Average chunk size is {metrics['average_chunk_chars']} characters."],
                recommendation="Use larger chunks or parent-child retrieval for tiny fragments.",
            )
        )

    if metrics["median_chunk_chars"] and (
        metrics["p95_chunk_chars"] / metrics["median_chunk_chars"] > HIGH_VARIANCE_RATIO
    ):
        diagnoses.append(
            Diagnosis(
                issue_type="CHUNK_BOUNDARY_SPLIT",
                severity="medium",
                evidence=[
                    "Chunk size variance is high: "
                    f"median={metrics['median_chunk_chars']}, p95={metrics['p95_chunk_chars']}."
                ],
                recommendation=(
                    "Use structure-aware chunking so long sections do not dominate retrieval."
                ),
            )
        )

    if metrics["duplicate_chunk_ratio"] > 0:
        diagnoses.append(
            Diagnosis(
                issue_type="CHUNK_BOUNDARY_SPLIT",
                severity="medium",
                evidence=[f"Duplicate chunk ratio is {metrics['duplicate_chunk_ratio']:.1%}."],
                recommendation="Deduplicate chunks before building retrieval indexes.",
            )
        )

    if metrics["metadata_coverage"] < 0.8:
        diagnoses.append(
            Diagnosis(
                issue_type="MISSING_METADATA",
                severity="medium",
                evidence=[
                    f"Only {metrics['metadata_coverage']:.1%} of chunks have source metadata."
                ],
                recommendation=(
                    "Add source_file, page_number, heading, and document_version metadata."
                ),
            )
        )

    if metrics["starts_mid_sentence_ratio"] > 0.3 or metrics["ends_mid_sentence_ratio"] > 0.3:
        diagnoses.append(
            Diagnosis(
                issue_type="CHUNK_BOUNDARY_SPLIT",
                severity="medium",
                evidence=[
                    f"{metrics['starts_mid_sentence_ratio']:.1%} of chunks start mid-sentence.",
                    f"{metrics['ends_mid_sentence_ratio']:.1%} of chunks end mid-sentence.",
                ],
                recommendation="Use sentence or heading-aware chunk boundaries.",
            )
        )

    return diagnoses


def _normalize(text: str) -> str:
    return " ".join(text.lower().split())


def _percentile(values: list[int], percentile: int) -> int:
    ordered = sorted(values)
    index = min(len(ordered) - 1, round((percentile / 100) * (len(ordered) - 1)))
    return ordered[index]


def _starts_mid_sentence(text: str) -> bool:
    stripped = text.lstrip()
    if not stripped:
        return False
    return stripped[0].islower()


def _ends_mid_sentence(text: str) -> bool:
    stripped = text.rstrip()
    if not stripped:
        return False
    return stripped[-1] not in ".!?:;`)]}"
