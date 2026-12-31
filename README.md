# Enterprise Intelligent Knowledge Assistant (RAG, Transformers & Agentic AI)

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python) ![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green?logo=fastapi) ![pgvector](https://img.shields.io/badge/pgvector-HNSW-blueviolet) ![LangGraph](https://img.shields.io/badge/LangGraph-stateful-orange) ![License](https://img.shields.io/badge/license-MIT-blue)

**Single Project & Internship Weekly Submissions Repository** — **Yash Suresh Chaudhari** (`2505102310003`), M.Sc. (Data Science) Sem IV, Parul University | Host Organization: **Brainybeam Info-Tech PVT LTD**, Ahmedabad (External Guide: **Mr. Sagar Jasani**).

## Weekly Internship Task Submissions

All weekly tasks are tracked chronologically inside this single repository via [submissions/](submissions/README.md) and Git tags:

| Week | Assigned | Deliverable Focus | Status & Key Metrics | Direct Links |
| :---: | :---: | :--- | :--- | :--- |
| **Week 01** | `14 Dec 2026` | Permitted corpus, supported formats, RBAC access boundaries, exclusions & 45-question benchmark | `PASS` — `20` manifest docs (`12` Tier A + `8` Tier B), `10` exclusions, `45` Q&A, `85` checks | [Index](submissions/week-01/README.md) · [Report (.docx)](docs/week-01/Week01_RAG_Project_Report_Yash_Chaudhari_Final.docx) · [Matrix (.xlsx)](docs/week-01/Week01_Document_Inventory_and_QA_Matrix_Final.xlsx) · [ZIP](docs/week-01/Week01_Enterprise_RAG_Submission_Final.zip) |
| **Week 02** | `21 Dec 2026` | Format-specific extraction (`.pdf`, `.docx`, `.md`, `.txt`, `.csv`), headings, page refs, metadata & spot-checks | `PASS` — `18` files, `49` parts, `24/24` Tier A tables, `69` headings, `12/12` spot-checks (`100.0%`), `93 passed` pytest | [Index](submissions/week-02/README.md) · [Report (.docx)](docs/week-02/Week02_RAG_Project_Report_Yash_Chaudhari_Final.docx) · [Summary (.md)](docs/week-02/Week_02_Task_Extraction_Headings_Metadata_and_Validation.md) · [ZIP](docs/week-02/Week02_Enterprise_RAG_Submission_Final.zip) |
| **Week 03** | `28 Dec 2026` | Compare chunk sizes & overlap (`8` configs × `3` retrievers) using `40` labeled evidence passages & fragmentation metrics | `PASS` — `900/150` ★ hits `90.9%` R@5, `89.8%` R@3, `30.5%` EvP@5, `0.0%` splits, `100%` tbl headers, `96 passed` pytest | [Index](submissions/week-03/README.md) · [Report (.docx)](docs/week-03/Week03_RAG_Project_Report_Yash_Chaudhari_Final.docx) · [Summary (.md)](docs/week-03/Week_03_Task_Chunking_Comparison_and_Validation.md) · [ZIP](docs/week-03/Week03_Enterprise_RAG_Submission_Final.zip) |
| **Major Report** | — | Complete 14-module Major Project Documentation | 45 pages, 9 architecture/UML/EDA diagrams | [Report (.docx)](docs/major-report/Enterprise_Intelligent_Knowledge_Assistant_Project_Report.docx) · [Report (.md)](docs/major-report/PROJECT_REPORT.md) |

---

A production-grade Retrieval-Augmented Generation system built with FastAPI, LangGraph, and pgvector. Adapted across 14 modules with local Hugging Face Sentence Transformers (`all-MiniLM-L6-v2`, 384 dims), bounded LangGraph workflows (QA, Summarize, Compare, Draft Report), Streamlit UI, RAGAS sweep + PostgreSQL `eval_runs`, Docker Compose stack, EDA/benchmark notebooks, and Power BI setup.

---

## Architecture

![Enterprise Intelligent Knowledge Assistant Architecture](docs/diagrams/fig_5_1_architecture.png)

```
Client
  │
  ├── POST /ask/stream          Server-Sent Events (streaming tokens)
  ├── POST /ask                 Full RAG answer
  ├── POST /search              Retrieval only
  └── POST /feedback            Thumbs up / down
        │
        ▼
  JWT Auth + Rate Limiting      (60 req/min per user, domain + actions → AccessFilter)
        │
        ▼
  Query Router                  Deterministic NLP: semantic | hybrid
        │
        ├── Semantic path       Dense vector search (pgvector HNSW)
        └── Hybrid path         BM25 + Dense vector, parallel, merged with RRF
                │
                ▼
        Cross-Encoder Reranker  (local sentence-transformers or Cohere)
                │
                ▼
        Context-Hash Cache      pgvector — shared across roles when chunks are same
                │
                ├── HIT         Return cached answer (no LLM call)
                └── MISS        LangGraph RAG Workflow
                                  retrieve → grade → rewrite? → generate → ground
                                        │
                                        ▼
                                Conversation History   (6-turn window, pgvector)
                                        │
                                        ▼
                                Streaming SSE Response
```

---

## UI & API Screenshots

### Streamlit UI — RAG Knowledge Assistant

> **URL:** `http://localhost:8501`

![Streamlit UI](docs/screenshots/streamlit_ui.png)

**Ask Questions tab** — multi-turn chat with source citations and cache badge:

![Streamlit Ask](docs/screenshots/streamlit_ask.png)

---

### Swagger API Docs

> **URL:** `http://localhost:8000/docs`

![Swagger UI](docs/screenshots/swagger_ui.png)

---

## Stack

| Layer | Technology |
|---|---|
| API | FastAPI + Uvicorn |
| Workflow | LangGraph (stateful graph) |
| Vector DB | pgvector (HNSW index, JSONB metadata) |
| Sparse search | rank-bm25 (BM25Okapi) with in-memory corpus cache |
| Reranker | sentence-transformers cross-encoder / Cohere |
| LLM | OpenAI-compatible (`gpt-4o-mini` default; works with Ollama / OpenRouter / Groq) |
| Embeddings | Hugging Face `sentence-transformers/all-MiniLM-L6-v2` (384 dims, default) or OpenAI `text-embedding-3-small` |
| Auth | JWT (python-jose) — domain + actions claims |
| DB pool | psycopg-pool (min=2, max=10) |
| Retry | tenacity exponential backoff (OpenAI calls) |
| Migrations | Alembic |
| HTTP client | httpx (S3 presigned URL downloads) |
| Tracing | Langfuse + correlation ID middleware |
| CI | GitHub Actions + pytest-cov |
| Evaluation | RAGAS |

---

## Features

### Retrieval Pipeline (5 stages)

```
1. Query Router       — classifies query: keyword → hybrid, conceptual → semantic
2. BM25 Search        — sparse keyword retrieval (exact terms, codes, acronyms)
3. Dense Search       — pgvector cosine similarity (HNSW index)
4. RRF Merge          — Reciprocal Rank Fusion: 1/(60+rank_bm25) + 1/(60+rank_dense)
5. Cross-Encoder      — reranks candidate pool, returns top_k
```

BM25 runs against an in-memory corpus cache — no full table scan on warm requests. Cache is invalidated automatically when documents are indexed or deleted. Dense vector search runs in parallel via `ThreadPoolExecutor`.

### LangGraph Workflow

```
retrieve_context → grade_context → [needs rewrite?]
                                        │ yes
                                   rewrite_query → retrieve_context
                                        │ no
                                   generate_answer → check_grounding → END
```

### JWT Authentication

Token payload:
```json
{
  "sub": "you@company.com",
  "domain": "hr",
  "actions": ["read:public", "read:internal", "read:confidential"],
  "exp": 1750000000
}
```

`domain` → department filter in pgvector WHERE clause
`actions` → max access level (highest level present in the list)

### RBAC

Two-dimension filtering runs inside pgvector before the HNSW scan:

```sql
WHERE metadata_json->>'department' = ANY(%s)
  AND (metadata_json->>'access_level_int')::int <= %s
```

Access levels: `public=0`, `internal=1`, `confidential=2`, `restricted=3`

### Semantic Answer Cache

Keyed on `SHA-256(question + context_hash)` where `context_hash = SHA-256(sorted chunk IDs)`.

Roles with different access filters sharing the same retrieved chunks share the same cache entry — one LLM call serves both.

Two tiers:
- Exact hash match → sub-millisecond
- Semantic similarity (pgvector cosine > 0.92) → ~100ms (embedding only, no LLM)

### Multi-turn Conversation

`conversation_id` returned on first turn, sent back on follow-ups. Last 6 turns injected into rewrite and generation prompts. Full history stored in pgvector for audit.

### Document Ingestion

**Supported formats:** `.txt`, `.md`, `.pdf`, `.docx`, `.csv` (controlled, capped at `10,000` rows)

PDF (`PyMuPDF` + `pdfplumber`), Word (`.docx`), Markdown (`.md`), and CSV (`.csv`) tables are extracted as structured markdown chunks (`content_type="table"`) — never split mid-row. Headings, page references, and document metadata are preserved.

**Change detection (two-tier):**
```
Tier 1 — mtime check  (free OS syscall, no file read)
  mtime unchanged → skip entirely

Tier 2 — content hash  (read file, SHA-256 of extracted text)
  hash unchanged → update mtime only, skip re-index
  hash changed   → delete old chunks atomically → re-index
```

**Event-driven ingestion (production):**
```
S3 upload → S3 Event → Lambda → POST /documents/ingest-s3
  Lambda reads object tags (department, access_level)
  Lambda generates presigned URL
  RAG API downloads via presigned URL, runs change detection
```

### Rate Limiting

Fixed window counter per JWT `sub`, stored in PostgreSQL (`rate_limit_counters`). Default: 60 req/min.
Returns `429 Too Many Requests` with `Retry-After` header.
Applied to `/search`, `/ask`, `/ask/stream`, `/documents/summarize`, `/documents/compare`, and `/documents/draft-report`.

### User Feedback

```
POST /feedback  →  { question, rating: "positive"|"negative", answer, sources, comment }
```

Auto-triage on negative ratings:
- `max(source.score) < 0.25` → `failure_mode: "retrieval"` (wrong chunks)
- `max(source.score) >= 0.25` → `failure_mode: "generation"` (hallucination)

### Evaluation (RAGAS)

```bash
python tests/run_evaluation.py                              # compare semantic vs hybrid
python tests/run_evaluation.py --mode hybrid --top-k 4      # single config
python tests/run_evaluation.py --sweep --top-k 3,5,8        # full config sweep → CSV + eval_runs
```

Metrics: `context_precision`, `context_recall`, `faithfulness`, `answer_relevancy`, `unsupported_claim_rate`, `mean_latency_ms`

Question banks: `tests/eval_dataset.json` (`12` starter Q&A pairs) and `data/eval/golden_questions.json` (`45` Week 01 enterprise benchmark questions).

---

## Local Setup

### Prerequisites

- Python 3.11+
- Docker (for pgvector)
- Git

### 1. Clone and create virtual environment

```bash
git clone https://github.com/cyash6788-sys/brainybeam-enterprise-rag-assistant.git
cd brainybeam-enterprise-rag-assistant
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

> **Evaluation extras** (`ragas`, `datasets`) are in a separate file to keep the install lean. Install them only when you need to run RAGAS evaluations:
> ```bash
> pip install -r requirements-eval.txt
> ```

### 3. Start pgvector

```bash
docker-compose -f docker-compose.pgvector.yml up -d
```

Verify:
```bash
docker ps  # should show postgres container running on port 5433
```

### 4. Configure environment

```bash
cp .env.example .env
```

Edit `.env` — minimum required:
```env
OPENAI_API_KEY=sk-...
POSTGRES_URL=postgresql://rag:rag@localhost:5433/rag
JWT_SECRET=your-secret-key-at-least-32-chars-long
```

Full `.env.example` documents all options.

### 5. Run database migrations

```bash
alembic upgrade head
```

This creates all 8 tables (`chunks`, `documents`, `ingest_jobs`, `conversations`, `query_cache`, `user_feedback`, `rate_limit_counters`, `eval_runs`) with correct indexes. Run this on every deployment after pulling new migrations.

### 6. Start the API

```bash
uvicorn app.main:app --reload --port 8000
```

On startup the API:
- Validates production secrets (`JWT_SECRET`, `OPENAI_API_KEY`)
- Initialises the DB connection pool (min=2, max=10)
- Checks embedding dimension consistency against stored vectors
- Reaps any jobs stuck in `processing` from a previous crash
- Runs `sync_directory("data/sample_docs")` to index any new/changed documents
- Starts a background sync task (every 5 minutes by default)

### 7. Ingest sample documents

```bash
# Requires a valid JWT — generate one first (see Auth section below)
curl -X POST http://localhost:8000/documents/ingest-samples \
  -H "Authorization: Bearer $TOKEN"
```

---

## API Reference

### Auth

All retrieval endpoints require `Authorization: Bearer <token>`.

Generate a test token:
```python
from jose import jwt
import time

token = jwt.encode(
    {
        "sub": "you@company.com",
        "domain": "hr",
        "actions": ["read:public", "read:internal", "read:confidential"],
        "exp": int(time.time()) + 3600,
    },
    "change-me-in-production",
    algorithm="HS256",
)
print(token)
```

### Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/health` | No | Deep health check (DB probe) |
| POST | `/documents/ingest-samples` | JWT | Index sample docs folder |
| POST | `/documents/upload` | JWT | Upload a file (async job) — 50MB max, allowlisted types |
| GET | `/documents/status/{job_id}` | No | Poll async job |
| POST | `/documents/sync` | JWT | Scan folder for changes |
| POST | `/documents/ingest-s3` | No | S3 event trigger (Lambda) |
| GET | `/documents` | No | List indexed documents |
| POST | `/documents/summarize` | JWT + rate limit | Bounded multi-doc Executive Summary with citations |
| POST | `/documents/compare` | JWT + rate limit | Bounded side-by-side comparison & conflict table (2+ docs) |
| POST | `/documents/draft-report` | JWT + rate limit | Structured Markdown report + optional `.docx` export |
| POST | `/search` | JWT + rate limit | Retrieval only |
| POST | `/ask` | JWT + rate limit | Full RAG answer |
| POST | `/ask/stream` | JWT + rate limit | Streaming SSE answer |
| POST | `/feedback` | JWT | Submit `"positive"` / `"negative"` rating (`201 Created`) |
| GET | `/feedback/summary` | JWT | Aggregate stats |
| GET | `/feedback/triage` | JWT | Negative feedback list (max 500 rows) |
| GET | `/feedback` | JWT | Export feedback logs (max 5000 rows, for Power BI CSV) |
| GET | `/conversations/{id}` | JWT (owner only) | Conversation history |
| GET | `/cache/stats` | JWT | Cache hit counts |
| DELETE | `/cache` | JWT | Flush cache |
| GET | `/debug/chunks` | JWT (local/dev only) | Inspect stored chunks |

### POST /ask

```bash
curl -X POST http://localhost:8000/ask \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the PTO policy?",
    "top_k": 4,
    "search_mode": "auto",
    "conversation_id": null
  }'
```

Response:
```json
{
  "answer": "Full-time employees receive 20 paid time off days...",
  "sources": [{"source": "hr_policy.md", "page": null, "score": 0.91}],
  "grounded": true,
  "workflow_steps": ["router: hybrid", "retrieved 4 chunks", "generated answer"],
  "conversation_id": "abc-123"
}
```

### POST /ask/stream (SSE)

```bash
curl -X POST http://localhost:8000/ask/stream \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the PTO policy?"}' \
  --no-buffer
```

Event stream:
```
data: {"type": "step", "text": "retrieved 4 chunks via hybrid + reranked via local"}
data: {"type": "token", "text": "Full-time"}
data: {"type": "token", "text": " employees"}
data: {"type": "done", "sources": [...], "grounded": true}
```

### POST /feedback

```bash
curl -X POST http://localhost:8000/feedback \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the PTO policy?",
    "rating": "negative",
    "answer": "Employees get 15 days...",
    "comment": "Wrong — it is 20 days",
    "sources": [{"source": "hr_policy.md", "score": 0.85}]
  }'
```

---

## Testing

### Run RAGAS evaluation

RAGAS and its dependencies are not installed by default (they pull in a heavy ML stack). Install the eval extras first:

```bash
pip install -r requirements-eval.txt
python tests/run_evaluation.py
```

Compare semantic vs hybrid on 12 golden questions. Reports saved to `tests/eval_reports/`.

### Manual smoke test

```bash
# 1. Health check (no auth required)
curl http://localhost:8000/health
# → {"status": "ok", "db": "ok", "env": "local", "app": "..."}

# 2. Generate a test token
export TOKEN=$(python -c "
from jose import jwt; import time
print(jwt.encode({
  'sub': 'test@co.com',
  'domain': 'hr',
  'actions': ['read:public', 'read:internal', 'read:confidential'],
  'exp': int(time.time()) + 3600,
}, 'change-me-in-production', algorithm='HS256'))
")

# 3. Ingest sample documents (requires auth)
curl -X POST http://localhost:8000/documents/ingest-samples \
  -H "Authorization: Bearer $TOKEN"

# 4. List indexed documents
curl http://localhost:8000/documents

# 5. Ask a question
curl -X POST http://localhost:8000/ask \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question": "How many PTO days do employees get?"}'

# 6. Check cache stats (requires auth)
curl http://localhost:8000/cache/stats \
  -H "Authorization: Bearer $TOKEN"

# 7. Ask same question again (should be cache hit — no LLM call)
curl -X POST http://localhost:8000/ask \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question": "How many PTO days do employees get?"}'

# 8. Multi-turn follow-up (send conversation_id from step 5)
curl -X POST http://localhost:8000/ask \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question": "What about sick leave?", "conversation_id": "CONV_ID_FROM_STEP_5"}'
```

### Pytest

```bash
pytest tests/ -v
```

---

## Production Hardening

### Connection Pool

All database access goes through a shared `psycopg_pool.ConnectionPool` (min=2, max=10) initialised at startup. No per-request connections — eliminates PostgreSQL connection limit exhaustion under load.

### OpenAI Retry

All embedding and LLM calls are wrapped with `tenacity` exponential backoff — 3 attempts, 1–10 second wait. Transient rate limits and 500 errors are retried automatically without failing the request.

### Startup Safety Checks

Before accepting any traffic, the API validates:
- `JWT_SECRET` is not the default insecure value and is at least 32 characters (non-local envs)
- `OPENAI_API_KEY` is set (non-local envs)
- Stored embedding dimensions match `EMBEDDING_DIMENSIONS` setting — catches model switches that would produce garbage similarity scores

### Database Migrations (Alembic)

Schema is managed with Alembic. All 8 tables are defined in versioned migrations under `alembic/versions/` (`0001_initial_schema.py`, `0002_query_cache_context_hash.py`, `0003_add_eval_runs.py`).

```bash
alembic upgrade head      # apply all migrations
alembic current           # check current version
alembic downgrade -1      # roll back one migration
```

Never run `CREATE TABLE` manually — always add a new migration file.

### BM25 Corpus Cache

The BM25 corpus (all chunk texts) is cached in memory after the first hybrid search. Subsequent searches skip the full table scan entirely. The cache is version-stamped and invalidated automatically on every chunk insert or delete.

### Correlation IDs

Every request is assigned a UUID (`X-Request-ID` header). The ID is injected into every log record so concurrent requests can be traced across log lines. Clients can supply their own ID in the request header and it will be echoed back.

```
2026-06-27 14:23:01 a3f8b2c1-... app.retrieval.qa INFO Rewriting query...
2026-06-27 14:23:01 a3f8b2c1-... app.graph.nodes  INFO Grounding check passed
```

### Stuck Job Recovery

On startup, `reap_stuck_jobs()` marks any ingest job stuck in `processing` for more than 10 minutes as `failed`. Prevents jobs from being permanently stuck after a worker crash or pod eviction.

### CI/CD

GitHub Actions runs on every push and PR to `main`:
- Spins up a live `pgvector/pgvector:pg16` database service
- Runs the full test suite with `pytest --cov=app --cov-fail-under=60`
- Fails the build if coverage drops below 60%

---

## Production Ingestion: S3 + Lambda

```
Document author uploads file to S3 with tags: department=hr, access_level=confidential
        ↓
S3 Event Notification (ObjectCreated / ObjectRemoved)
        ↓
Lambda (lambda/s3_ingest_trigger.py)
  reads object tags, generates presigned URL
  calls POST /documents/ingest-s3
        ↓
RAG API downloads via presigned URL
  runs two-tier change detection
  if changed: delete old chunks → re-index
  returns { job_id }
```

Lambda needs `s3:GetObject` IAM permission. RAG API needs no S3 credentials.

---

## Authentication (JWT)

```
JWT_SECRET="your-secret-key-min-32-chars"
JWT_ALGORITHM="HS256"

action → access level:
  "read:public"        → 0
  "read:internal"      → 1
  "read:confidential"  → 2
  "read:restricted"    → 3
```

`domain=admin` or `domain=all` grants cross-department access.

---

## RBAC (`app/access/rbac.py`)

```
Role               Departments                     Max Level      Level Int
admin              all                             restricted     3
security_engineer  security, all                   restricted     3
security_team      security, all_employees, all    restricted     3
hr_manager         hr, all                         confidential   2
finance_team       finance, all_employees, all     confidential   2
manager            hr, finance, all_employees, all confidential   2
hr_staff           hr                              internal       1
support_agent      product                         internal       1
employee           hr, product, all                public         0
guest              all                             public         0
anonymous          all                             public         0
```

> **Note:** The Week 01 conceptual matrix in `data/manifest/access_boundary_policy.yaml` defines target enterprise scopes where `employee` includes `internal` (`all_employees`) and `hr_staff` includes `confidential` (`hr`, `all_employees`); live JWT auth enforces `sub`, `domain`, and `actions[]` claims directly via `_build_pgvector_where()`.

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `APP_NAME` | `Enterprise Intelligent Knowledge Assistant` | Application display name |
| `OPENAI_API_KEY` | — | Required only when using OpenAI for LLM or embeddings |
| `OPENAI_BASE_URL` | — | Optional (OpenRouter, Ollama `http://localhost:11434/v1`, Groq) |
| `OPENAI_CHAT_MODEL` | `gpt-4o-mini` | Generation model |
| `OPENAI_EMBEDDING_MODEL` | `text-embedding-3-small` | Used when `EMBEDDING_PROVIDER=openai` |
| `EMBEDDING_PROVIDER` | `huggingface` | `huggingface` (local, no key) or `openai` |
| `HF_EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | Local Sentence Transformers model |
| `EMBEDDING_DIMENSIONS` | `384` | Vector column dimension (`384` for `all-MiniLM-L6-v2`) |
| `AGENT_MAX_STEPS` | `4` | Max step budget for bounded LangGraph workflows |
| `POSTGRES_URL` | `postgresql://rag:rag@localhost:5433/rag` | pgvector connection |
| `RERANKER_BACKEND` | `local` | `local` / `cohere` / `none` |
| `RERANKER_MODEL` | `cross-encoder/ms-marco-MiniLM-L-6-v2` | Local reranker |
| `RERANKER_TOP_N` | `20` | Candidate pool for reranker |
| `JWT_SECRET` | `change-me-in-production` | **Change this** (≥32 chars outside `local`) |
| `JWT_ALGORITHM` | `HS256` | |
| `RATE_LIMIT_REQUESTS` | `60` | Per user per window |
| `RATE_LIMIT_WINDOW_SECONDS` | `60` | Window size |
| `CACHE_TTL_HOURS` | `24` | Answer cache TTL |
| `CACHE_SEMANTIC_THRESHOLD` | `0.92` | Cosine similarity floor |
| `SYNC_ON_STARTUP` | `true` | Sync docs folder on API start |
| `SYNC_INTERVAL_SECONDS` | `300` | Background sync interval (0=off) |
| `LANGFUSE_PUBLIC_KEY` | — | Optional tracing |
| `LANGFUSE_SECRET_KEY` | — | Optional tracing |
| `OPENAI_RETRY_ATTEMPTS` | `3` | Tenacity retry count for OpenAI calls |
| `OPENAI_RETRY_MIN_WAIT` | `1.0` | Minimum wait between retries (seconds) |
| `OPENAI_RETRY_MAX_WAIT` | `10.0` | Maximum wait between retries (seconds) |
| `DB_POOL_MIN_SIZE` | `2` | Min DB connections in pool |
| `DB_POOL_MAX_SIZE` | `10` | Max DB connections in pool |
| `APP_ENV` | `local` | `local` / `development` / `production` — gates startup assertions and debug endpoints |

---

## Project Structure

```
app/
├── main.py                  FastAPI app, all 21 endpoints, lifespan startup/shutdown
├── config.py                Pydantic settings + assert_production_ready() + assert_embedding_dimensions()
├── db.py                    psycopg_pool connection pool (init_pool / close_pool / get_conn)
├── llm.py                   HuggingFace local embeddings + OpenAI LLM/embeddings with tenacity retry
├── reporting.py             Word (.docx) report export helper
├── correlation.py           X-Request-ID middleware + CorrelationIdFilter for logs
├── middleware.py            Langfuse tracing middleware
├── tracing.py               Langfuse tracer initialization
├── access/
│   └── rbac.py              Role policies, department/level maps
├── auth/
│   ├── dependencies.py      require_auth / optional_auth FastAPI deps
│   ├── jwt.py               Token decode, claims → AccessFilter
│   └── rate_limit.py        Fixed-window counter, require_rate_limit dep
├── cache/
│   └── query_cache.py       Two-tier answer cache (exact + semantic)
├── conversation/
│   └── store.py             Conversation history + owner_subject column + get_owner()
├── evaluation/
│   └── runner.py            RAGAS evaluation runner
├── feedback/
│   └── store.py             Feedback store + failure mode triage
├── graph/
│   ├── nodes.py             LangGraph nodes (QA, summarize, compare, draft_report)
│   ├── state.py             RagState TypedDict
│   └── workflow.py          Graph assembly + run_rag_workflow / run_agent_workflow
├── ingestion/
│   ├── chunking.py          RecursiveCharacterTextSplitter (tables kept intact)
│   ├── document_store.py    documents + ingest_jobs + reap_stuck_jobs()
│   ├── inventory.py         Permitted corpus inventory, boundary checks, secret/PII regex scans
│   ├── loaders.py           Heading-aware PyMuPDF+pdfplumber / docx / md / txt / csv loaders
│   ├── models.py            IngestionResult, SourceDocument, TextChunk
│   └── pipeline.py          ingest_file, sync_directory, ingest_from_s3 (httpx)
└── retrieval/
    ├── bm25_cache.py        In-memory BM25 corpus cache with version invalidation
    ├── hybrid_search.py     BM25Okapi + RRF
    ├── models.py            Pydantic request/response models (Field length validation)
    ├── qa.py                answer_question, search_knowledge_base
    ├── query_router.py      Deterministic NLP classifier
    ├── reranker.py          CrossEncoder / Cohere / none
    ├── streaming.py         SSE async generator
    └── vector_store.py      pgvector CRUD + RBAC filtering + bump_corpus_version()

alembic/
├── env.py                   Alembic config (reads POSTGRES_URL from settings)
└── versions/
    ├── 0001_initial_schema.py           Core 7 tables + indexes
    ├── 0002_query_cache_context_hash.py Add context_hash column
    └── 0003_add_eval_runs.py            Add eval_runs table (8th table)

data/
├── sample_docs/             6 starter sample files
├── permitted_corpus/        Week 01 controlled synthetic corpus (12 docs) + public ref catalog
├── manifest/                inventory CSVs, exclusion log, access boundary policies
├── eval/                    45-question golden benchmark + Week 03 labeled evidence (v2.0, 40 passages)
├── extracted/               Week 02 JSONL/CSV/JSON validation outputs
└── chunking/                Week 03 chunking benchmark CSVs & JSON report

docs/
├── README.md                Documentation index
├── week-01/                 Week 01 report (.docx), matrix (.xlsx), summary (.md), bundle (.zip)
├── week-02/                 Week 02 report (.docx), summary (.md), bundle (.zip)
├── week-03/                 Week 03 report (.docx), summary (.md), bundle (.zip)
├── major-report/            45-page Major Project Report (.docx + .md)
├── diagrams/                Architecture, UML, ERD, DFD, EDA, RAGAS, Week 02 & Week 03 charts
├── screenshots/             Streamlit UI & Swagger UI captures
└── guides/langfuse/         Optional Langfuse observability setup guides
submissions/                 Unified Brainybeam weekly submission index (week-01, week-02, week-03)
scripts/                     Week 01–03 verification, demo scripts, Postman collection & tracing check
notebooks/                   01_document_chunk_eda.ipynb, 02_ragas_benchmark_analysis.ipynb
powerbi/                     Power BI Desktop connection & DAX dashboard guide
lambda/                      AWS Lambda S3 event trigger
streamlit_app.py             5-tab Streamlit web UI
Dockerfile                   Container build for FastAPI + Streamlit
docker-compose.pgvector.yml  postgres + app + streamlit stack

.github/
└── workflows/
    └── ci.yml               CPU PyTorch + pytest + pgvector service + 60% coverage gate

tests/
├── eval_dataset.json        12 starter golden Q&A pairs
├── eval_reports/            RAGAS JSON/CSV reports (gitignored)
├── run_evaluation.py        CLI evaluation & config sweep script
├── test_corpus_inventory.py Week 01 corpus & RBAC boundary tests
├── test_milestones.py       Milestones 1–8 tests
├── test_unit.py             Core unit tests
├── test_vector_math.py      Cosine similarity / vector math tests
├── test_week02_extraction.py Week 02 extraction & parity tests
└── test_week03_chunking.py  Week 03 chunking, header-loss & recall tests

requirements.txt             API + UI + ML + test dependencies
requirements-eval.txt        Eval extras: ragas + datasets (install separately)
```

