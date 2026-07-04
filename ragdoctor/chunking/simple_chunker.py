from ragdoctor.core.models import Chunk, Document


class SimpleChunker:
    def __init__(self, chunk_size: int = 800, overlap: int = 100) -> None:
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if overlap < 0:
            raise ValueError("overlap cannot be negative")
        if overlap >= chunk_size:
            raise ValueError("overlap must be smaller than chunk_size")
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_documents(self, documents: list[Document]) -> list[Chunk]:
        chunks: list[Chunk] = []
        for document in documents:
            chunks.extend(self.chunk_document(document))
        return chunks

    def chunk_document(self, document: Document) -> list[Chunk]:
        text = document.text.strip()
        if not text:
            return []

        chunks: list[Chunk] = []
        start = 0
        index = 0
        step = self.chunk_size - self.overlap

        while start < len(text):  # pragma: no branch
            end = min(start + self.chunk_size, len(text))
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append(
                    Chunk(
                        id=f"{document.id}#{index}",
                        document_id=document.id,
                        text=chunk_text,
                        start_char=start,
                        end_char=end,
                        metadata=dict(document.metadata),
                    )
                )
            if end == len(text):
                break
            start += step
            index += 1

        return chunks
