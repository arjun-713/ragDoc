# Testing

RAGDoctor is quality-gated as an engineering tool, not a demo script.

## Test Layout

```text
tests/
  unit/
  integration/
  fixtures/
```

Unit tests cover individual analyzers, loaders, retrieval utilities, config
parsing, and report helpers.

Integration tests cover CLI behavior, end-to-end audit flows, JSON report shape,
and docs-only inspection.

## Coverage

Coverage is enforced at 100%.

```bash
make check
```

Expected result:

```text
pytest --cov=ragdoctor
coverage 100.00%
```

## What The Tests Cover

Loaders:

- text loading
- Markdown loading
- PDF page extraction
- PDF page metadata
- ignored unsupported files

Document analysis:

- empty documents
- short documents
- noisy OCR-like documents
- duplicate documents
- affected file/page evidence

Chunk analysis:

- small chunks
- large chunks
- duplicate chunks
- missing metadata
- boundary split signals
- metadata preservation

Retrieval:

- BM25 ranking
- expected evidence matching
- retrieval miss
- low retrieval depth
- no-question and no-run edge cases

Actual RAG runs:

- actual hit@5
- actual MRR
- citation mismatch
- answer with no retrieved context
- run file validation

CLI:

- `audit`
- `inspect-docs`
- `--config`
- `--runs`
- `--output`
- invalid paths
- invalid JSON

## Fixture Strategy

Fixtures are intentionally small. PDF fixtures are generated in tests with
`reportlab` rather than committed as binary files.

This keeps tests readable, deterministic, and easy to modify.
