from ragdoctor.loaders import load_documents
from ragdoctor.loaders.base import DocumentLoader
from ragdoctor.loaders.markdown_loader import MarkdownLoader
from ragdoctor.loaders.text_loader import TextLoader


def test_text_and_markdown_loaders_attach_source_metadata(tmp_path) -> None:
    text_path = tmp_path / "notes.txt"
    markdown_path = tmp_path / "policy.md"
    nested_dir = tmp_path / "nested"
    ignored_path = tmp_path / "data.json"
    nested_dir.mkdir()
    text_path.write_text("plain notes", encoding="utf-8")
    markdown_path.write_text("# Policy\n\nRefunds are available.", encoding="utf-8")
    ignored_path.write_text("{}", encoding="utf-8")

    documents = load_documents(tmp_path)

    assert len(documents) == 2
    assert {document.metadata["source_file"] for document in documents} == {
        "notes.txt",
        "policy.md",
    }
    assert {document.metadata["suffix"] for document in documents} == {".txt", ".md"}


def test_individual_loaders_and_protocol_import() -> None:
    assert DocumentLoader is not None
    assert isinstance(TextLoader(), TextLoader)
    assert isinstance(MarkdownLoader(), TextLoader)
