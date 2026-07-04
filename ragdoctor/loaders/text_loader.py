from pathlib import Path

from ragdoctor.core.models import Document


class TextLoader:
    def load(self, path: Path) -> Document:
        text = path.read_text(encoding="utf-8")
        return Document(
            id=str(path),
            path=str(path),
            text=text,
            metadata={"source_file": path.name, "suffix": path.suffix.lower()},
        )

