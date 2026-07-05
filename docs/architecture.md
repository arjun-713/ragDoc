# Architecture

## Pipeline

1. Load documents
2. Extract text
3. Chunk documents
4. Analyze document and chunk quality
5. Build retrieval indexes
6. Run eval questions
7. Compare retrieval results with expected evidence
8. Classify failures
9. Generate recommendations
10. Render reports

## Package Layout

```txt
ragdoctor/
  cli.py
  core/
  loaders/
  chunking/
  retrieval/
  diagnosis/
  judges/
  reports/
```

The current scaffold implements text/Markdown/PDF loading, simple chunking, document/chunk analysis, local BM25 retrieval, expected evidence matching, project config files, actual RAG run comparison, and terminal/JSON reporting.
