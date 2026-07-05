from pathlib import Path

from reportlab.pdfgen import canvas

from ragdoctor.chunking.simple_chunker import SimpleChunker
from ragdoctor.loaders import load_documents
from ragdoctor.loaders.pdf_loader import PdfLoader


def test_pdf_loader_extracts_pages_with_source_metadata(tmp_path) -> None:
    pdf_path = tmp_path / "policy.pdf"
    _write_pdf(pdf_path, ["Refunds are available within 7 days.", "Email support for help."])

    documents = PdfLoader().load(pdf_path)

    assert len(documents) == 2
    assert "Refunds are available" in documents[0].text
    assert documents[0].metadata == {
        "source_file": "policy.pdf",
        "page_number": 1,
        "suffix": ".pdf",
    }
    assert documents[1].metadata["page_number"] == 2


def test_load_documents_includes_pdf_pages(tmp_path) -> None:
    pdf_path = tmp_path / "policy.pdf"
    _write_pdf(pdf_path, ["Refunds are available within 7 days."])

    documents = load_documents(tmp_path)

    assert len(documents) == 1
    assert documents[0].metadata["source_file"] == "policy.pdf"


def test_chunks_preserve_pdf_page_metadata(tmp_path) -> None:
    pdf_path = tmp_path / "policy.pdf"
    _write_pdf(pdf_path, ["Refunds are available within 7 days."])
    document = PdfLoader().load(pdf_path)[0]

    chunk = SimpleChunker(chunk_size=200, overlap=0).chunk_document(document)[0]

    assert chunk.metadata["source_file"] == "policy.pdf"
    assert chunk.metadata["page_number"] == 1
    assert chunk.metadata["suffix"] == ".pdf"


def test_pdf_loader_handles_pdf_with_no_pages(monkeypatch, tmp_path) -> None:
    pdf_path = tmp_path / "empty.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n%%EOF")

    class EmptyReader:
        pages: list = []

        def __init__(self, path: Path) -> None:
            self.path = path

    monkeypatch.setattr("ragdoctor.loaders.pdf_loader.PdfReader", EmptyReader)

    documents = PdfLoader().load(pdf_path)

    assert len(documents) == 1
    assert documents[0].text == ""
    assert documents[0].metadata["page_number"] == 0


def _write_pdf(path: Path, page_texts: list[str]) -> None:
    pdf = canvas.Canvas(str(path))
    for text in page_texts:
        pdf.drawString(72, 720, text)
        pdf.showPage()
    pdf.save()
