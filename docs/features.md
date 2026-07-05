# Features and Milestones

## v0.1 Skeleton

- Typer CLI
- document loading
- simple chunking
- chunk analysis
- terminal report

Acceptance:

```bash
ragdoctor audit tests/fixtures/docs --questions tests/fixtures/questions.json
```

## Implemented Deterministic Checks

- empty documents
- very short documents
- duplicate documents
- noisy extraction signal
- document metadata coverage
- chunk size statistics
- duplicate chunks
- chunk metadata coverage
- likely mid-sentence chunk boundaries
- BM25 retrieval scoring
- expected evidence location
- hit@k and MRR
- retrieval miss and version drift diagnosis
- JSON report output
- docs-only inspection with `inspect-docs`
- project config with `ragdoctor.yml`
- actual RAG run analysis with `--runs`
- PDF loading with `source_file`, `page_number`, and `suffix` metadata
- diagnosis evidence that names affected files/pages

## Next Milestones

1. Heading-aware chunking
2. Dense retrieval comparison
3. Optional AI judge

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
