# Enterprise Knowledge Assistant (Week 7 Day 5)

A training implementation of a Retrieval-Augmented Generation (RAG) assistant over company documents.

## Features mapped to the assignment

- 50+ document corpus (52 synthetic DOCX examples supplied by `scripts/generate_corpus.py`)
- PDF, DOCX and CSV ingestion
- Stable chunk IDs, source metadata, file SHA-256 hashes and incremental cache
- Vector-style TF-IDF retrieval + BM25 + Reciprocal Rank Fusion (RRF)
- Optional cross-encoder reranker (candidate top 50 -> final top 5)
- Optional query normalization/rewrite switch
- Citation validation and source metadata
- FastAPI `POST /ask`, `GET /health`, API key protection and Swagger UI
- Six mocked-LLM API tests plus RRF/configuration tests
- 20-question golden dataset and experiment log starter

## 1. Windows / VS Code setup

Use Python 3.11 or 3.12 for the smoothest compatibility with the ML dependencies. Python 3.14 may not yet have compatible wheels for every dependency.

```powershell
cd enterprise-knowledge-assistant
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation for this terminal only:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

If `py -3.12` is unavailable, install Python 3.12 from python.org, enable the launcher, restart VS Code and retry. Check:
```powershell
py --list
python --version
```

## 2. Generate the 52-document demo corpus

```powershell
python scripts/generate_corpus.py
```

The generated documents are synthetic examples for learning. Replace them with approved company material for real use. Add PDF, DOCX or CSV files under `data/raw/`; nested folders are supported.

## 3. Ingest and prove incremental indexing

```powershell
$env:PYTHONPATH = "src"
python scripts/build_index.py
python scripts/build_index.py
```

The first run indexes the generated documents. The second run should report the files as unchanged and zero re-indexed. Exact chunk totals depend on the chunk settings and document content. The index is stored in `indexes/chunks.json`; per-file cache is in `data/processed/file_cache.json`.

CSV: each CSV data row becomes a text record, with its row number stored in the page metadata field. DOCX has no page-number metadata. PDF page numbers are one-based.

## 4. Run tests

```powershell
$env:PYTHONPATH = "src"
pytest -q
```

The API suite contains six tests using a fake retriever and mocked generator. The retrieval/config suite tests RRF and config validation.

## 5. Start the API

Edit `.env` and change `API_KEY` to a long random secret. Default `LLM_PROVIDER=offline` uses a local extractive response and does not need an API key from an LLM provider.

```powershell
$env:PYTHONPATH = "src"
uvicorn knowledge_assistant.api:app --reload
```

Open:
- Home: http://127.0.0.1:8000/
- Swagger: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

In Swagger, authorize the request with header `X-API-Key` and the value from `.env`. `POST /ask` JSON:
```json
{"question":"How many casual leaves do employees receive?"}
```

Example PowerShell request:
```powershell
$headers = @{"X-API-Key"="change-this-development-key"}
$body = @{question="How many casual leaves do employees receive?"} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask -Headers $headers -ContentType "application/json" -Body $body
```

## 6. Retrieval configuration and ablation

Edit `.env`:
- `USE_BM25=true|false`
- `USE_RERANKER=true|false`
- `TOP_K=5`
- `CANDIDATE_K=50`
- `USE_QUERY_REWRITING=true|false`

Suggested four experiments:
1. Vector only: BM25 false, reranker false
2. Hybrid RRF: BM25 true, reranker false
3. Vector + reranker: BM25 false, reranker true
4. Hybrid + reranker: BM25 true, reranker true

Run the 10-question hit-rate comparison using the questions you select from the golden dataset. Record Hit@5 and latency in your report. The supplied TF-IDF vector search is a lightweight lexical baseline, not a neural semantic embedding model. For production-grade semantic retrieval, replace it with sentence-transformer embeddings and a vector database. The optional cross-encoder uses `sentence-transformers`; first use downloads the configured model.

## 7. RAGAS evaluation

The golden dataset is `evaluation/golden_questions.json` (20 questions, including five intentionally unanswerable questions). Run:
```powershell
$env:PYTHONPATH = "src"
python evaluation/run_evaluation.py
```

This creates `evaluation/evaluation_results.csv`. The script reports a grounding proxy for local smoke testing and explicitly does **not** label that proxy as RAGAS faithfulness.

For a real RAGAS run, put an evaluator `OPENAI_API_KEY` in `.env` (this is separate from the API server key; `LLM_PROVIDER` can remain `offline`). Then run the command above. The script builds the RAGAS dataset with `question`, `answer`, `contexts`, and `ground_truth`, and evaluates `faithfulness`, `answer_relevancy`, `context_precision`, and `context_recall`. It saves per-question output to `evaluation/ragas_metrics.csv` and mean scores to `evaluation/ragas_summary.json`. Keep credentials private. RAGAS APIs can change; if an import/API error occurs, check the installed RAGAS documentation. Record the measured values in `evaluation/experiment_log.csv`. Do not claim faithfulness > 0.85 unless your run demonstrates it.

Improvement loop:
1. Inspect low-faithfulness examples and missing/irrelevant contexts.
2. Adjust chunk size/overlap, hybrid retrieval, prompt grounding or reranker.
3. Rebuild index and rerun the same 20 questions.
4. Save before/after metrics and notes in `experiment_log.csv`.

## 8. Citation and confidence notes

Every generated factual answer must contain a citation matching a retrieved source. If validation fails, the API returns the fixed fallback and no sources. The confidence field is a transparent lexical-overlap heuristic (0 to 1), **not** a calibrated probability. DOCX and CSV citations use `p.n/a` or row number as applicable; the API source object preserves `page` as null or row number.

## 9. GitHub submission

Create the required branch:
```powershell
git init
git checkout -b feature/knowledge-assistant
git add .
git commit -m "Build enterprise knowledge assistant with hybrid RAG"
```

Create an empty GitHub repository, then:
```powershell
git remote add origin https://github.com/YOUR_USERNAME/enterprise-knowledge-assistant.git
git push -u origin feature/knowledge-assistant
```

Open a Pull Request from `feature/knowledge-assistant` to `main`. Add screenshots of Swagger `/docs`, test results, ingestion run 1/run 2, retrieval ablation table and RAGAS before/after metrics to the PR description. After review, merge the PR.

## 10. Seven-minute demo outline

- 0:00–0:45: problem and architecture
- 0:45–1:45: show 52-document corpus and ingestion summary
- 1:45–2:30: prove second ingestion skips unchanged documents
- 2:30–3:30: explain vector + BM25 + RRF + reranker
- 3:30–4:30: ask a question in Swagger and show inline citation/source
- 4:30–5:15: show API key protection and tests
- 5:15–6:15: show retrieval ablation and RAGAS before/after results
- 6:15–7:00: limitations, next steps and conclusion

## Limitations

This is a complete educational starter, not a production deployment. It uses TF-IDF as its default vector retrieval baseline; reranking is optional and requires a model download. Offline generation is extractive. The confidence score is heuristic. Add access-control filtering, robust observability, persistent vector storage, privacy review, document-level permissions and a properly configured RAGAS evaluator before production use.
