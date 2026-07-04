from pathlib import Path
from typing import Protocol

from ragdoctor.core.models import Document


class DocumentLoader(Protocol):
    def load(self, path: Path) -> Document:
        """Load one document from disk."""

