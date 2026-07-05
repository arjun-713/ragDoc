# Product

RAGDoctor is a local-first debugging tool for RAG pipelines.

The product question is:

> Why is my RAG pipeline failing, and what should I change first?

RAGDoctor should feel closer to `pytest`, `eslint`, or `lighthouse` than to a
dashboard. It is meant to be run by developers in a repository, in CI, or during
local debugging.

## Positioning

RAGDoctor is:

- a CLI-first RAG diagnosis tool
- a deterministic evidence collector
- a baseline retrieval benchmark
- a corpus and chunk quality analyzer
- a CI-friendly report generator

RAGDoctor is not:

- a RAG framework
- a vector database UI
- a tracing SaaS
- a generic eval platform
- a LangSmith or Langfuse clone
- a prompt playground

## Product Principles

- **Local-first**: no hosted service is required.
- **Deterministic-first**: Python analysis should produce hard evidence before any AI judge is considered.
- **Evidence-first**: every diagnosis should point to a file, page, chunk, rank, or concrete metric.
- **Fix-first**: recommendations should be practical and specific.
- **Framework-agnostic**: users should not need LangChain or LlamaIndex.
- **CI-friendly**: JSON output should remain stable enough for automation.

## Primary Workflows

### Inspect Documents

```bash
ragdoctor inspect-docs ./docs
```

Use this when a team has a corpus but no eval set yet. It analyzes extraction,
metadata, and chunk quality.

### Audit A Corpus

```bash
ragdoctor audit ./docs --questions questions.json
```

Use this when a team has eval questions and expected evidence. RAGDoctor checks
whether the evidence exists in the corpus and whether a local BM25 baseline can
retrieve it.

### Audit A Real RAG Run

```bash
ragdoctor audit ./docs --questions questions.json --runs runs.json
```

Use this when a team can export retrieved contexts, answers, and citations from
their actual RAG app. RAGDoctor compares the app output against expected evidence.

## Current Product Boundary

RAGDoctor currently analyzes:

- documents
- chunks
- metadata
- BM25 baseline retrieval
- expected evidence
- actual retrieved context exports
- citations

It does not yet analyze:

- embedding model quality directly
- vector DB internals
- reranker internals
- prompt templates
- semantic answer correctness through an LLM judge

Those may come later, but the deterministic foundation comes first.
