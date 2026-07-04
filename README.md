# RAGDoctor

RAGDoctor is a local-first CLI for debugging broken RAG pipelines.

It is not a RAG framework, tracing platform, or dashboard. The first goal is a command that tells a developer what is failing and what to change first.

```bash
ragdoctor audit ./docs --questions eval.json
```

## Current MVP

The initial scaffold supports:

- loading `.txt` and `.md` documents
- simple deterministic chunking
- document and chunk quality analysis
- local BM25 retrieval benchmarking
- expected evidence matching
- a Rich terminal report

Run the fixture audit:

```bash
pip install -e ".[dev]"
ragdoctor audit tests/fixtures/docs --questions tests/fixtures/questions.json
```

Write a JSON report:

```bash
ragdoctor audit tests/fixtures/docs --questions tests/fixtures/questions.json --output report.json
```

Inspect document and chunk quality before you have eval questions:

```bash
ragdoctor inspect-docs tests/fixtures/docs
```

Or run through Python:

```bash
python -m ragdoctor.cli audit tests/fixtures/docs --questions tests/fixtures/questions.json
```
