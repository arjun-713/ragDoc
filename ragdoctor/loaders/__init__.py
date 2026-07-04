from pathlib import Path

from ragdoctor.core.models import Document
from ragdoctor.loaders.markdown_loader import MarkdownLoader
from ragdoctor.loaders.text_loader import TextLoader


def load_documents(path: Path) -> list[Document]:
    loaders = {
        ".md": MarkdownLoader(),
        ".txt": TextLoader(),
    }
    documents: list[Document] = []
    for file_path in sorted(path.rglob("*")):
        if not file_path.is_file():
            continue
        loader = loaders.get(file_path.suffix.lower())
        if loader is None:
            continue
        documents.append(loader.load(file_path))
    return documents


__all__ = ["load_documents"]

