from pathlib import Path

from pypdf import PdfReader

from ragdoctor.core.models import Document


class PdfLoader:
    def load(self, path: Path) -> list[Document]:
        reader = PdfReader(path)
        documents: list[Document] = []

        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            documents.append(
                Document(
                    id=f"{path}#page={index}",
                    path=str(path),
                    text=text,
                    metadata={
                        "source_file": path.name,
                        "page_number": index,
                        "suffix": path.suffix.lower(),
                    },
                )
            )

        if not documents:
            return [
                Document(
                    id=f"{path}#page=0",
                    path=str(path),
                    text="",
                    metadata={
                        "source_file": path.name,
                        "page_number": 0,
                        "suffix": path.suffix.lower(),
                    },
                )
            ]

        return documents
