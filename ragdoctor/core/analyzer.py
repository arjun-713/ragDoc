from collections import Counter
from string import ascii_letters, digits

from ragdoctor.core.models import Diagnosis, Document

MIN_USEFUL_DOCUMENT_CHARS = 80
NOISY_SYMBOL_RATIO = 0.30


def analyze_documents(documents: list[Document]) -> tuple[dict[str, float | int], list[Diagnosis]]:
    metrics = _document_metrics(documents)
    diagnoses: list[Diagnosis] = []

    empty_documents = [document for document in documents if not document.text.strip()]
    if empty_documents:
        diagnoses.append(
            Diagnosis(
                issue_type="DOCUMENT_EXTRACTION_FAILURE",
                severity="high",
                evidence=[
                    f"{len(empty_documents)} document(s) have no extracted text.",
                    f"Affected: {_format_document_list(empty_documents)}",
                ],
                recommendation="Check document parsing before tuning retrieval.",
            )
        )

    short_documents = [
        document
        for document in documents
        if 0 < len(document.text.strip()) < MIN_USEFUL_DOCUMENT_CHARS
    ]
    if short_documents:
        diagnoses.append(
            Diagnosis(
                issue_type="DOCUMENT_EXTRACTION_FAILURE",
                severity="medium",
                evidence=[
                    f"{len(short_documents)} document(s) are shorter than "
                    f"{MIN_USEFUL_DOCUMENT_CHARS} characters.",
                    f"Affected: {_format_document_list(short_documents)}",
                ],
                recommendation="Verify extraction quality for very short documents.",
            )
        )

    if metrics["duplicate_document_ratio"] > 0:
        duplicate_documents = _duplicate_documents(documents)
        diagnoses.append(
            Diagnosis(
                issue_type="DOCUMENT_EXTRACTION_FAILURE",
                severity="medium",
                evidence=[
                    f"Duplicate document ratio is {metrics['duplicate_document_ratio']:.1%}.",
                    f"Affected: {_format_document_list(duplicate_documents)}",
                ],
                recommendation="Remove duplicate documents before chunking and indexing.",
            )
        )

    if metrics["noisy_document_count"] > 0:
        noisy_documents = [
            document for document in documents if _symbol_ratio(document.text) > NOISY_SYMBOL_RATIO
        ]
        diagnoses.append(
            Diagnosis(
                issue_type="DOCUMENT_EXTRACTION_FAILURE",
                severity="high",
                evidence=[
                    (
                        f"{metrics['noisy_document_count']} document(s) have a high "
                        "symbol/noise ratio."
                    ),
                    f"Affected: {_format_document_list(noisy_documents)}",
                ],
                recommendation="Improve PDF/OCR extraction before evaluating retrieval.",
            )
        )

    if metrics["metadata_coverage"] < 1:
        diagnoses.append(
            Diagnosis(
                issue_type="MISSING_METADATA",
                severity="medium",
                evidence=[f"Document metadata coverage is {metrics['metadata_coverage']:.1%}."],
                recommendation="Attach source_file metadata to every loaded document.",
            )
        )

    return metrics, diagnoses


def summarize_issue_counts(diagnoses: list[Diagnosis]) -> dict[str, int]:
    counts = Counter(diagnosis.issue_type for diagnosis in diagnoses)
    return dict(sorted(counts.items()))


def _document_metrics(documents: list[Document]) -> dict[str, float | int]:
    if not documents:
        return {
            "document_count": 0,
            "empty_document_count": 0,
            "short_document_count": 0,
            "duplicate_document_ratio": 0,
            "noisy_document_count": 0,
            "average_document_chars": 0,
            "metadata_coverage": 0,
        }

    text_lengths = [len(document.text.strip()) for document in documents]
    normalized_texts = [_normalize(document.text) for document in documents]
    duplicate_count = len(normalized_texts) - len(set(normalized_texts))
    metadata_count = sum(1 for document in documents if document.metadata.get("source_file"))

    return {
        "document_count": len(documents),
        "empty_document_count": sum(1 for length in text_lengths if length == 0),
        "short_document_count": sum(
            1 for length in text_lengths if 0 < length < MIN_USEFUL_DOCUMENT_CHARS
        ),
        "duplicate_document_ratio": round(duplicate_count / len(documents), 3),
        "noisy_document_count": sum(
            1 for document in documents if _symbol_ratio(document.text) > NOISY_SYMBOL_RATIO
        ),
        "average_document_chars": round(sum(text_lengths) / len(text_lengths), 1),
        "metadata_coverage": round(metadata_count / len(documents), 3),
    }


def _symbol_ratio(text: str) -> float:
    stripped = text.strip()
    if not stripped:
        return 0

    allowed = set(ascii_letters + digits + " \n\t\r.,;:?!'\"-_/()[]{}#%&+*=<>|@$")
    unusual_count = sum(1 for character in stripped if character not in allowed)
    punctuation_count = sum(
        1 for character in stripped if not character.isalnum() and not character.isspace()
    )
    symbol_count = max(unusual_count, punctuation_count)
    return symbol_count / len(stripped)


def _normalize(text: str) -> str:
    return " ".join(text.lower().split())


def _duplicate_documents(documents: list[Document]) -> list[Document]:
    seen: dict[str, Document] = {}
    duplicates: list[Document] = []
    for document in documents:
        normalized = _normalize(document.text)
        if normalized in seen:
            duplicates.extend([seen[normalized], document])
        else:
            seen[normalized] = document
    return duplicates


def _format_document_list(documents: list[Document], limit: int = 5) -> str:
    labels = [_document_label(document) for document in documents[:limit]]
    if len(documents) > limit:
        labels.append(f"+{len(documents) - limit} more")
    return ", ".join(labels)


def _document_label(document: Document) -> str:
    source_file = document.metadata.get("source_file") or document.path
    page_number = document.metadata.get("page_number")
    if page_number is not None:
        return f"{source_file}#page={page_number}"
    return str(source_file)
