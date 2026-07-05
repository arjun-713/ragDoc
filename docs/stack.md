# Stack

RAGDoctor uses a deliberately small Python stack.

## Runtime

- Python 3.11+
- Typer for the CLI
- Rich for terminal reports
- Pydantic for data models
- pypdf for basic PDF text extraction

## Development

- pytest
- pytest-cov
- coverage
- Ruff
- mypy
- reportlab for generated PDF test fixtures

## Quality Gate

Run:

```bash
make check
```

This executes:

```bash
ruff check .
ruff format .
mypy ragdoctor
pytest --cov=ragdoctor
```

Coverage is set to 100%.

## Intentional Non-Dependencies

Basic usage does not require:

- OpenAI
- Anthropic
- LangChain
- LlamaIndex
- vector databases
- embedding model downloads
- local LLM runtimes

## Future Dependencies

These should be added only when the product case is clear:

- `sentence-transformers` for optional dense retrieval comparison
- Jinja2 for HTML report generation
- LiteLLM or Ollama for optional AI judging

Dependency rule: if a dependency does not improve diagnosis quality, do not add it.
