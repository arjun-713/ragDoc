# RAGDoctor

RAGDoctor is a local-first, CLI-first diagnosis tool for broken RAG pipelines.

Product question:

> Why is my RAG pipeline failing, and what should I change first?

Core rule: keep the engine deterministic-first. Use Python analysis for hard evidence, and add optional AI judgment only where deterministic checks are not enough.

## Current Build State

RAGDoctor now supports:

- `ragdoctor inspect-docs DOCS_PATH`
- `ragdoctor audit DOCS_PATH --questions QUESTIONS_PATH`
- `ragdoctor audit --config ragdoctor.yml`
- optional actual RAG run input with `--runs runs.json`
- `.txt`, `.md`, and `.pdf` loading
- PDF page metadata preservation
- deterministic document, chunk, retrieval, citation, and run-output checks
- terminal and JSON reports
- 100% coverage quality gate

Do not add AI judge, dense retrieval, HTML reports, dashboards, LangChain, or SaaS concerns until the deterministic pipeline needs them.

## Docs

- [Product brief](docs/product.md)
- [Features and milestones](docs/features.md)
- [Stack](docs/stack.md)
- [Architecture](docs/architecture.md)
- [Testing](docs/testing.md)
