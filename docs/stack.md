# Stack

## Required

- Python 3.11+
- Typer for CLI
- Rich for terminal output
- Pydantic for data models
- pytest for tests
- ruff for linting

## Later

- `pypdf` or PyMuPDF for PDF extraction
- `sentence-transformers` for optional dense retrieval
- Jinja2 for HTML reports
- LiteLLM and Ollama support for optional judging

BM25 is currently implemented locally to keep the first CLI dependency-light.

Basic usage must not require cloud APIs, LangChain, LlamaIndex, or dense model downloads.
