from pathlib import Path

from ragdoctor.core.models import Document
from ragdoctor.loaders.base import DocumentLoader
from ragdoctor.loaders.markdown_loader import MarkdownLoader
from ragdoctor.loaders.pdf_loader import PdfLoader
from ragdoctor.loaders.text_loader import TextLoader


def load_documents(path: Path) -> list[Document]:
    loaders: dict[str, DocumentLoader] = {
        ".md": MarkdownLoader(),
        ".pdf": PdfLoader(),
        ".txt": TextLoader(),
    }
    documents: list[Document] = []
    for file_path in sorted(path.rglob("*")):
        if not file_path.is_file():
            continue
        loader = loaders.get(file_path.suffix.lower())
        if loader is None:
            continue
        loaded = loader.load(file_path)
        if isinstance(loaded, list):
            documents.extend(loaded)
        else:
            documents.append(loaded)
    return documents


__all__ = ["load_documents"]
