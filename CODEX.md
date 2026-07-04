# RAGDoctor

RAGDoctor is a local-first, CLI-first diagnosis tool for broken RAG pipelines.

Product question:

> Why is my RAG pipeline failing, and what should I change first?

Core rule: keep the engine deterministic-first. Use Python analysis for hard evidence, and add optional AI judgment only where deterministic checks are not enough.

## Current Build Target

Implement the v0.1 deterministic skeleton:

- `ragdoctor audit DOCS_PATH --questions QUESTIONS_PATH`
- load `.txt` and `.md` files
- chunk documents with a simple chunker
- compute chunk statistics
- print a terminal report

Do not add AI judge, dense retrieval, HTML reports, dashboards, LangChain, or SaaS concerns in this phase.

## Docs

- [Product brief](docs/product.md)
- [Features and milestones](docs/features.md)
- [Stack](docs/stack.md)
- [Architecture](docs/architecture.md)
- [Testing](docs/testing.md)

