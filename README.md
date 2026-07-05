# RAGDoctor

RAGDoctor is a local-first CLI for diagnosing broken Retrieval-Augmented Generation
pipelines.

It is not a RAG framework, hosted tracing platform, dashboard, or eval library clone.
It is a developer tool built to answer one question:

> Why is my RAG pipeline failing, and what should I change first?

RAGDoctor inspects your corpus, chunks, expected evidence, baseline retrieval, and
optional real RAG run output. It reports concrete failure signals such as noisy PDF
extraction, missing source metadata, bad chunk boundaries, retrieval misses, low
retrieval depth, and citation mismatches.

```bash
ragdoctor audit --config ragdoctor.yml
```

## Why RAGDoctor

Most RAG failures are not mysterious model problems. They are usually boring
engineering problems:

- the answer is in the corpus but not retrieved
- PDF extraction produced empty or noisy text
- chunks are too small, too large, duplicated, or split mid-sentence
- metadata is missing, so citations cannot be trusted
- the eval set points to a different document version
- the app retrieves the wrong source and still generates an answer

RAGDoctor is designed to make those failures obvious, reproducible, and CI-friendly.

## Current Capabilities

- CLI-first audit workflow
- `.txt`, `.md`, and `.pdf` document loading
- PDF page-level metadata: `source_file`, `page_number`, `suffix`
- deterministic document quality checks
- deterministic chunk quality checks
- local BM25 baseline retrieval
- expected evidence matching
- actual RAG run analysis through `--runs`
- citation mismatch detection
- project config through `ragdoctor.yml`
- Rich terminal reports
- JSON reports for CI and downstream tooling
- Ruff, mypy, pytest, and 100% coverage gate

## Install For Development

```bash
python -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
```

Run the full quality gate:

```bash
make check
```

The gate runs:

```text
ruff check .
ruff format .
mypy ragdoctor
pytest --cov=ragdoctor
```

Coverage is intentionally enforced at 100%.

## Quick Start

Inspect document and chunk quality before you have eval questions:

```bash
ragdoctor inspect-docs ./docs
```

Audit a corpus with eval questions:

```bash
ragdoctor audit ./docs --questions questions.json
```

Audit using a project config:

```bash
ragdoctor audit --config ragdoctor.yml
```

Write a JSON report:

```bash
ragdoctor audit --config ragdoctor.yml --output report.json
```

Compare against real RAG application output:

```bash
ragdoctor audit ./docs --questions questions.json --runs runs.json
```

## Project Config

`ragdoctor.yml` is intentionally small and repo-friendly:

```yaml
docs_path: ./docs
questions_path: ./questions.json
runs_path: ./runs.json
chunk_size: 800
chunk_overlap: 100
output: ./ragdoctor-report.json
```

CLI arguments override config values where both are provided.

## Questions Format

```json
[
  {
    "id": "q1",
    "question": "What is the refund period?",
    "expected_answer": "Customers can request a refund within 7 days.",
    "expected_sources": ["refund_policy.pdf"],
    "expected_evidence": "Customers may request a refund within 7 days of purchase."
  }
]
```

Required fields:

- `id`
- `question`

High-value optional fields:

- `expected_sources`
- `expected_evidence`
- `expected_answer`

`expected_evidence` is the strongest signal. It lets RAGDoctor prove whether the
answer exists in the loaded corpus and whether retrieval actually found it.

## RAG Runs Format

Pass real output from your RAG application with `--runs`:

```json
[
  {
    "question_id": "q1",
    "answer": "Customers can request a refund within 7 days.",
    "retrieved_context": [
      {
        "chunk_id": "refund_policy.pdf#page=2#chunk=0",
        "source": "refund_policy.pdf",
        "rank": 1,
        "score": 0.95,
        "text": "Customers may request a refund within 7 days of purchase."
      }
    ],
    "citations": ["refund_policy.pdf"]
  }
]
```

RAGDoctor uses this to detect:

- actual retrieval misses
- expected evidence retrieved below top-k
- answers generated with no retrieved context
- citations that do not include the expected source

## Example Output

```text
RAGDoctor Report

Overall health: 74.0/100
Documents loaded: 12
Chunks created: 184
Main issue: RETRIEVAL_MISS (high)

Document quality
Chunk quality
Retrieval
RAG run
Diagnoses
Recommendations
```

Reports are evidence-first. A diagnosis should name the failed query, affected file
or page, rank information, and the first fix to try.

## What RAGDoctor Does Not Do

RAGDoctor does not:

- host your data
- require cloud APIs
- replace LangChain, LlamaIndex, or vector databases
- provide auth, teams, RBAC, or dashboards
- send your corpus to an LLM
- claim semantic judgment when deterministic evidence is enough

The core engine is deterministic-first. Optional AI judging may come later, but it
is not required for the current tool.

## Repository Layout

```text
ragdoctor/
  cli.py
  core/
  loaders/
  chunking/
  retrieval/
  reports/

tests/
  unit/
  integration/
  fixtures/

docs/
```

## Development Status

RAGDoctor is in an early but quality-gated MVP stage. The deterministic foundation
is intentionally being built before AI judging, dense retrieval comparison, or
HTML reporting.

Next major product areas:

1. heading-aware chunking
2. richer retrieval comparison
3. better citation/support analysis
4. optional AI judge for semantic generation failures
