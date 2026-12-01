# FaultSense Copilot

RAG assistant for plant maintenance and safety, built on Azure. It answers fault-code, troubleshooting and safety questions from equipment manuals, OSHA/CSB documents and internal work orders, with verifiable citations.

> Status: Phase 1 (baseline RAG) complete. Reranking, caching, guardrails, evals and security testing in progress.

## Features

| Feature | Status |
|---|---|
| Hybrid retrieval (BM25 + vector, RRF) with metadata filters | Done |
| Citations resolved in code (no model-invented references) | Done |
| Semantic reranking | Planned |
| Exact + semantic cache, prompt-cache-friendly prompts | Planned |
| Input/output guardrails (Prompt Shields, PII, groundedness) | Planned |
| LLM-as-judge evals with CI regression gate | Planned |
| Prompt-injection and safety-bypass test suite | Planned |

## Architecture

```
Client -> FastAPI
  -> [guardrails: planned] -> [cache: planned]
  -> Azure AI Search (hybrid: BM25 + 512-dim vectors)
  -> [reranker: planned]
  -> Azure OpenAI gpt-4.1-mini (grounded prompt, passage-number citations)
  -> [output checks: planned] -> answer + citations + per-stage latency/tokens
```

## Corpus

~25 public PDFs plus 30 synthetic internal records, 2,984 chunks:
- Equipment manuals: ABB ACS580, Siemens SINAMICS / S7-1200, Atlas Copco, Grundfos, Fanuc, and others
- Safety regulations: OSHA 1910.147 (LOTO), 1910.212, OSHA 3120, NIOSH
- Incident reports: CSB investigations (combustible dust, hot work, gas blow)
- Synthetic work orders and handover notes with PII, used for guardrail tests

The documents are not included in this repo. Download them from the vendor, OSHA and CSB sites and place them in `data/raw/{manuals,regulations,incidents}`.

## Design decisions

- **512-dim embeddings** (`text-embedding-3-small`) to fit the Azure AI Search free tier (index ~14 MB, vectors ~19 MB).
- **Citations by passage number.** The model cites `[1]`, and code maps it to file and page. An earlier version let the model write file names and it invented them.
- **Strict grounding.** The assistant refuses when the context lacks the answer.
- **Separate judge model** (gpt-5.2) for evals, so the generator doesn't grade itself.

## Baseline results (14 questions, file-level hit)

| Retrieval | hit@5 | MRR |
|---|---|---|
| Keyword | 1.00 | 0.90 |
| Vector | 0.93 | 0.86 |
| Hybrid | 1.00 | 0.92 |

Latency baseline (one query): total 7.9 s (embed 1.4 s, search 1.9 s, LLM 4.5 s), 3,114 prompt tokens.

## Results across phases




| Metric | Baseline | + Rerank | + Cache | + Guardrails |
|---|---|---|---|---|
| Faithfulness | TBD | TBD | TBD | TBD |
| p50 latency | TBD | TBD | TBD | TBD |
| Cost / query | TBD | TBD | TBD | TBD |
| Injection block rate | TBD | n/a | n/a | TBD |

## Run locally

```bash
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # fill in Azure keys
python -m ingest.run_prepare
python -m ingest.create_index
python -m ingest.run_ingest
python -m uvicorn app.main:app --reload
```

## Stack
Azure OpenAI, Azure AI Search, FastAPI, PyMuPDF, tiktoken.