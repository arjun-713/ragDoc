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

## Next Milestones

1. Document and chunk quality checks
2. BM25 retrieval benchmark
3. Rule-based diagnosis engine
4. JSON report output
5. Optional AI judge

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

