# Features

This document tracks what RAGDoctor can do today and what should come next.

## Commands

### `inspect-docs`

```bash
ragdoctor inspect-docs ./docs
```

Analyzes documents and chunks without requiring eval questions.

Checks:

- document loading
- text extraction
- source metadata
- page metadata for PDFs
- chunk size distribution
- duplicate chunks
- likely bad chunk boundaries

### `audit`

```bash
ragdoctor audit ./docs --questions questions.json
```

Runs the full deterministic audit.

Checks:

- document quality
- chunk quality
- expected evidence location
- local BM25 retrieval
- hit@k
- MRR
- retrieval misses
- version drift

### `audit --runs`

```bash
ragdoctor audit ./docs --questions questions.json --runs runs.json
```

Compares real RAG application output against expected evidence.

Checks:

- actual retrieval hit@5
- actual MRR
- actual retrieval misses
- low retrieval depth
- generation with no retrieved context
- citation mismatch

## Supported Inputs

Documents:

- `.txt`
- `.md`
- `.pdf`

Config:

- `ragdoctor.yml`

Reports:

- Rich terminal report
- JSON report

## Implemented Deterministic Checks

Document checks:

- empty extracted text
- very short documents
- duplicate documents
- noisy OCR/extraction signal
- metadata coverage
- affected file/page names in diagnosis evidence

Chunk checks:

- chunk count
- average, median, and p95 chunk size
- chunks that are too small
- chunks that are too large
- duplicate chunks
- chunk metadata coverage
- likely mid-sentence starts and endings

Retrieval checks:

- local BM25 scoring
- expected evidence found in corpus
- expected evidence rank
- hit@5
- MRR
- retrieval miss
- low retrieval depth
- version drift

Actual run checks:

- app-provided retrieved contexts
- app-provided answers
- app-provided citations
- actual hit@5
- actual MRR
- actual retrieval miss
- citation mismatch
- answer with empty retrieved context

## Failure Types

- `DOCUMENT_EXTRACTION_FAILURE`
- `CHUNK_TOO_LARGE`
- `CHUNK_TOO_SMALL`
- `CHUNK_BOUNDARY_SPLIT`
- `MISSING_METADATA`
- `RETRIEVAL_MISS`
- `LOW_RETRIEVAL_DEPTH`
- `DENSE_RETRIEVAL_WEAKNESS`
- `KEYWORD_RETRIEVAL_WEAKNESS`
- `RERANKING_NEEDED`
- `GENERATION_UNGROUNDED`
- `GENERATION_INCOMPLETE`
- `CITATION_MISMATCH`
- `VERSION_DRIFT`
- `UNKNOWN`

## Next Milestones

1. Heading-aware Markdown chunking
2. Parent/child chunk metadata
3. Dense retrieval comparison
4. Reranking simulation
5. Optional AI judge for semantic answer support

Do not build the AI judge before the deterministic retrieval and chunking tools
are strong enough to explain common failures without model calls.
