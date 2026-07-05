# RAGDoctor

RAGDoctor is a local-first CLI for debugging broken RAG pipelines.

It is not a RAG framework, tracing platform, or dashboard. The first goal is a command that tells a developer what is failing and what to change first.

```bash
ragdoctor audit ./docs --questions eval.json
```

## Current MVP

The initial scaffold supports:

- loading `.txt` and `.md` documents
- loading `.pdf` documents with page metadata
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

PDF pages are loaded as page-level documents. Chunks preserve:

- `source_file`
- `page_number`
- `suffix`

Use a project config:

```bash
ragdoctor audit --config ragdoctor.yml
```

Example `ragdoctor.yml`:

```yaml
docs_path: ./docs
questions_path: ./questions.json
runs_path: ./runs.json
chunk_size: 800
chunk_overlap: 100
```

Pass actual RAG app output:

```bash
ragdoctor audit ./docs --questions questions.json --runs runs.json
```

Example `runs.json`:

```json
[
  {
    "question_id": "q1",
    "answer": "Customers can request a refund within 7 days.",
    "retrieved_context": [
      {
        "chunk_id": "refund_policy.md#0",
        "source": "refund_policy.md",
        "rank": 1,
        "score": 0.95,
        "text": "Customers may request a refund within 7 days of purchase."
      }
    ],
    "citations": ["refund_policy.md"]
  }
]
```

Or run through Python:

```bash
python -m ragdoctor.cli audit tests/fixtures/docs --questions tests/fixtures/questions.json
```
