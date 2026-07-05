# Architecture

RAGDoctor is organized as a small deterministic pipeline.

## High-Level Flow

```text
CLI
  -> config resolution
  -> document loading
  -> chunking
  -> document quality analysis
  -> chunk quality analysis
  -> optional BM25 baseline retrieval
  -> optional actual RAG run analysis
  -> diagnosis scoring
  -> terminal / JSON report
```

## Package Layout

```text
ragdoctor/
  cli.py

  core/
    analyzer.py
    config.py
    models.py
    pipeline.py

  loaders/
    base.py
    text_loader.py
    markdown_loader.py
    pdf_loader.py

  chunking/
    analyzer.py
    simple_chunker.py

  retrieval/
    analyzer.py
    bm25.py
    runs.py

  reports/
    json_report.py
    terminal.py
```

## Core Models

Important models:

- `AuditConfig`
- `Document`
- `Chunk`
- `EvalQuestion`
- `RetrievalResult`
- `RetrievedContext`
- `RagRun`
- `Diagnosis`
- `AuditReport`

The same `AuditReport` powers terminal output and JSON output.

## Document Loading

Current loaders:

- text
- Markdown
- PDF

PDF pages are represented as page-level `Document` objects. This lets chunks
inherit `page_number` without a special chunking path.

PDF metadata:

- `source_file`
- `page_number`
- `suffix`

## Chunking

The current chunker is intentionally simple and deterministic. It uses fixed
character windows with overlap.

Chunk metadata is copied from the source document. This is important because
later citation and support analysis depend on source metadata.

## Retrieval Analysis

RAGDoctor currently uses an internal BM25 implementation as a deterministic
baseline.

The baseline answers:

- does expected evidence exist in the corpus?
- can lexical retrieval find it?
- what rank was it found at?
- is the local baseline better or worse than the app's actual run?

## Actual RAG Run Analysis

Users can provide `runs.json` with:

- question ID
- generated answer
- retrieved context
- context rank and score
- citations

RAGDoctor compares those runs against the eval questions and expected evidence.
This is the bridge from corpus analysis to real RAG repo diagnosis.

## Reporting

Reports are deliberately evidence-first.

Terminal reports are for humans. JSON reports are for CI and downstream tooling.

JSON output should remain stable around these top-level keys:

- `overall_score`
- `diagnoses`
- `metrics`
- `recommendations`

## Design Constraints

- no cloud dependency for basic usage
- no hidden global state
- no framework-specific assumptions
- deterministic checks before AI judgment
- stable JSON shape for automation
- small modules with direct tests
