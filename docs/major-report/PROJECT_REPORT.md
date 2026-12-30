A  
# Project Report  
on  
**Enterprise Intelligent Knowledge Assistant**  
*Using RAG, Transformers and Agentic AI*

**Developed By**  
**Chaudhari Yash Suresh** (Enrollment No.: `2505102310003`)  
*(Individual Project)*

**as**  
Partial Fulfillment of **Semester IV** of  
**Master of Science (Data Science)**  
Academic Year **2026 – 2027**

**Under the Guidance of**  
- **Internal Guide:** *[To Be Assigned by Project Coordinator]*  
- **External Guide:** **Mr. Sagar Jasani** *(Project Manager, Brainybeam Info-Tech PVT LTD)*

**Submitted To**  
Department of MCA / M.Sc. (Data Science)  
Faculty of IT & Computer Science  
**Parul University, Vadodara**

---

## CERTIFICATE

This is to certify that the Major Project work entitled **"Enterprise Intelligent Knowledge Assistant Using RAG, Transformers and Agentic AI"** has been carried out individually and submitted by **Chaudhari Yash Suresh** (**Enrollment No.: 2505102310003**) in partial fulfillment of the requirements for the award of the degree of **Master of Science (Data Science)**, Semester IV, **Faculty of IT & Computer Science, Parul University, Vadodara**, during the Academic Year **2026 – 2027** (Project Duration: **14 September 2026 – 11 December 2026**).

The candidate has fulfilled all prescribed academic milestones, software implementation deliverables, and technical documentation standards under institutional supervision and external industry mentorship at **Brainybeam Info-Tech PVT LTD, Ahmedabad**.

| Role | Name & Designation | Signature |
| :--- | :--- | :--- |
| **Student** | Chaudhari Yash Suresh (`2505102310003`) | _______________________ |
| **Internal Guide** | *[To Be Assigned by Project Coordinator]* | _______________________ |
| **External Guide** | Mr. Sagar Jasani, Project Manager (Brainybeam Info-Tech PVT LTD) | _______________________ |
| **Head of Department** | Prof. Vivek Dave, HOD — Dept. of MCA / M.Sc. (Data Science) | _______________________ |
| **Dean** | Dr. Priya Swaminarayan, Dean — Faculty of IT & Computer Science | _______________________ |

**Place:** Parul University, Vadodara  
**Date of Submission:** December 2026

---

## PREFACE

Modern enterprises generate vast repositories of institutional knowledge distributed across PDFs, Word policies, standard operating procedures, Excel-style tabular schedules, Markdown runbooks, and compliance handbooks. Locating accurate, role-appropriate answers across these heterogeneous files—or synthesizing cross-document executive summaries and conflict comparisons—remains slow and error-prone when employees rely on manual folder navigation or keyword Ctrl+F matching. Conversely, connecting proprietary corporate files directly to naive, ungrounded Large Language Models (LLMs) introduces critical operational hazards: numerical hallucination, loss of structured table boundaries during chunking, absence of verifiable page-level citations, and unintentional cross-department data leakage across confidential documents.

As a **Master of Science (Data Science)** Semester IV candidate at **Parul University, Vadodara**, I undertook this individual capstone major project during my industry-aligned training period with **Brainybeam Info-Tech PVT LTD (Ahmedabad)** from **14 September 2026 to 11 December 2026** (spanning **75 working days** across 8 structured milestones). My goal was to engineer an auditable, production-oriented **Enterprise Intelligent Knowledge Assistant** unifying **Retrieval-Augmented Generation (RAG)**, **Dense Transformer Embeddings (`sentence-transformers/all-MiniLM-L6-v2`)**, **Cross-Encoder Neural Reranking**, and **Bounded Agentic AI Workflows (LangGraph)** over a unified **PostgreSQL + pgvector** data backbone.

This project report documents the entire software engineering lifecycle that I executed independently: from domain feasibility study, Mathematical/IR formulation, and calendar-tracked 75-day project scheduling, through multi-diagram system design (UML, Activity, Sequence, DFD, 8-table ERD), PyMuPDF + `pdfplumber` dual-pass document ingestion, Reciprocal Rank Fusion (RRF), bounded multi-document synthesis with `.docx` report export, five-tab Streamlit UX, RAGAS evaluation sweeps, Jupyter exploratory analytics, Power BI dashboard integration, Docker Compose orchestration, and 73-test automated verification.

---

## ACKNOWLEDGEMENT

I express my sincere gratitude to everyone whose academic support, industry guidance, and technical infrastructure made the completion of this Major Project possible.

First and foremost, I would like to thank **Parul University** and **Dr. Priya Swaminarayan** (Dean, Faculty of IT & Computer Science) along with **Prof. Vivek Dave** (Head of Department, Department of MCA / M.Sc. Data Science) for structuring the Semester IV curriculum around industry-grade capstone engineering and fostering an academic culture centered on applied data science.

I am deeply grateful to **Brainybeam Info-Tech PVT LTD, Ahmedabad**, and especially my External Guide **Mr. Sagar Jasani** (Project Manager, Brainybeam Info-Tech PVT LTD), for providing the real-world enterprise specification, regular technical code reviews, architectural feedback on RAG faithfulness and multi-agent bounding, and structured milestone checkpoints between September and December 2026.

I also extend my appreciation to my **Internal Project Guide** *[To Be Assigned by Project Coordinator]* and the faculty evaluators at Parul University for their upcoming and ongoing academic review checkpoints. Finally, I am grateful to my parents, family, and peers for their steady encouragement throughout the intensive 75-day engineering and documentation cycle.

**Chaudhari Yash Suresh**  
Enrollment No.: `2505102310003`  
M.Sc. (Data Science), Semester IV  
Parul University, Vadodara

---

## INDEX

| Section | Title |
| :--- | :--- |
| **Front Matter** | Certificate, Preface, Acknowledgement, Index, List of Figures & Tables |
| **Chapter 1** | **Introduction** (`1.1` Academic Profile, `1.2` Organizational Profile, `1.3` Problem Statement, `1.4` Objectives, `1.5` Scope) |
| **Chapter 2** | **System Study, Mathematical Foundations & Project Timeline** (`2.1` Existing Systems, `2.2` Proposed Architecture, `2.3` Comparison, `2.4` Formulas, `2.5` Tech Stack, `2.6` Hardware/Software, `2.7` Detailed Timeline & Dates) |
| **Chapter 3** | **System Analysis & Requirement Specification** (`3.1` Stakeholders, `3.2` Feasibility Study, `3.3` Functional Requirements, `3.4` Non-Functional Requirements, `3.5` RBAC Policies, `3.6` 14-Module Breakdown) |
| **Chapter 4** | **System Design & Database Architecture** (`4.1` Design Rationale, `4.2` Use Cases, `4.3` Activity Flow, `4.4` Sequence Flow, `4.5` DFD Level 0/1/2, `4.6` ERD & 8-Table Data Dictionary, `4.7` Standards) |
| **Chapter 5** | **System Implementation, Agent Workflows & Analytics** (`5.1` Architecture, `5.2` Config & LLM, `5.3` PyMuPDF Ingestion, `5.4` Hybrid Retrieval & Cache, `5.5` LangGraph Agents, `5.6` FastAPI APIs, `5.7` Streamlit 5-Tab UI, `5.8` Notebooks & RAGAS, `5.9` Power BI, `5.10` Docker Compose) |
| **Chapter 6** | **Software Testing, Verification & Deployment Guide** (`6.1` Testing Strategy, `6.2` Verification Results, `6.3` Detailed Test Matrix, `6.4` Defects Resolved, `6.5` Deployment & Runbook) |
| **Chapter 7** | **Conclusion & Future Enhancements** (`7.1` Conclusion, `7.2` Future Scope) |
| **Chapter 8** | **Bibliography & References** (`8.1` Academic Papers, `8.2` Official Technical Documentation) |

### List of Figures

| Figure | Description | Section |
| :--- | :--- | :--- |
| **Figure 2.1** | Major Project Implementation Timeline & Milestones (`14 Sep 2026 – 11 Dec 2026`) | Section 2.7 |
| **Figure 3.1** | Role-Based Enterprise Use Case Diagram (`Employee`, `Manager`, `Admin`, `Scheduler`, `Analyst`) | Section 4.2 |
| **Figure 4.1** | End-to-End Authenticated Hybrid RAG & Grounding Verification Activity Flow | Section 4.3 |
| **Figure 4.2** | Request Lifecycle Sequence Diagram Across Auth, Cache, pgvector, RRF & LangGraph | Section 4.4 |
| **Figure 4.3** | Data Flow Diagrams (Context Level 0 & Process Level 1 Decomposition) | Section 4.5 |
| **Figure 4.4** | Normalized 8-Table PostgreSQL + pgvector Entity-Relationship Diagram | Section 4.6 |
| **Figure 5.1** | Layered Enterprise Architecture & Docker Multi-Service Topology | Section 5.1 |
| **Figure 5.2** | Sample Corpus Chunk Cluster PCA Projection & Cosine Similarity Heatmap (`384-dim`) | Section 5.8 |
| **Figure 5.3** | RAGAS Evaluation Benchmark Template — Semantic vs. Hybrid vs. Hybrid+Rerank | Section 5.8 |

---

## Chapter 1: Introduction

### 1.1 Project Academic Profile

This Major Project was designed, developed, tested, and documented individually to satisfy the requirements of both **Parul University (M.Sc. Data Science, Semester IV)** and **Brainybeam Info-Tech PVT LTD** across all **14 specified modules**.

| Attribute | Project Specification |
| :--- | :--- |
| **Project Title** | Enterprise Intelligent Knowledge Assistant Using RAG, Transformers and Agentic AI |
| **Academic Program** | Master of Science (Data Science) — Semester IV (A.Y. 2026 – 2027) |
| **University & Department** | Parul University, Vadodara — Faculty of IT & Computer Science, Dept. of MCA / M.Sc. (Data Science) |
| **Student Name** | Chaudhari Yash Suresh |
| **Enrollment Number** | `2505102310003` |
| **Student Contact / Email** | `[Phone Redacted]` / `cyash6788@gmail.com` |
| **Team Composition** | Individual Project (Team Size: 1) |
| **Internal Guide** | *[To Be Assigned by Project Coordinator]* |
| **External Company** | Brainybeam Info-Tech PVT LTD, 7th Floor, Premchand House, Ashram Road, Ahmedabad 380009 |
| **External Guide** | Mr. Sagar Jasani (Project Manager, `https://brainybeam.com/`) |
| **Project Start Date** | `14 September 2026` |
| **Project Completion Date** | `11 December 2026` (75 Academic Working Days / 13 Calendar Weeks) |
| **Total Implemented Modules** | 14 Functional Modules + 8 Engineering Milestones + 73 Automated Tests |

### 1.2 Organizational Profile

#### Parul University (Academic Institution)
Parul University, located in Vadodara, Gujarat, integrates interdisciplinary undergraduate and postgraduate education across engineering, computer science, data analytics, and management. Under the **Faculty of IT & Computer Science**, the **M.Sc. (Data Science)** Semester IV Major Project emphasizes practical deployment of statistical machine learning, natural language processing (NLP), scalable backend architecture, and reproducible empirical evaluation rather than isolated toy notebooks.

#### Brainybeam Info-Tech PVT LTD (Industry Partner)
**Brainybeam Info-Tech PVT LTD** is a software development and enterprise IT consultancy headquartered at Premchand House, Ashram Road, Ahmedabad. Delivering custom Python web platforms, cloud-ready analytics tools, and applied Artificial Intelligence solutions, Brainybeam Info-Tech provided the **14-module Enterprise Intelligent Knowledge Assistant specification** that guided every engineering requirement—balancing high retrieval recall, zero ungrounded claims, RBAC compliance, local/cloud model flexibility, and executive Business Intelligence reporting.

### 1.3 Problem Statement & Enterprise Motivation

Corporate organizations maintain critical operational intelligence across HR benefits schedules, security compliance updates, incident runbooks, pricing tables, and support manuals. Traditional knowledge retrieval exhibits four recurring failure modes:

1. **Structural & Tabular Corruption in Naive Loaders:** Standard text extractors flatten multi-column PDF tables and `.docx` schedules into broken strings, severing benefit tiers from dollar amounts or SLA limits and corrupting downstream QA accuracy.
2. **Vocabulary Mismatch vs. Exact-Identifier Failures:** Pure keyword search (BM25 / SQL `LIKE`) fails when employees paraphrase concepts (e.g., asking *"remote work stipend"* when the policy writes *"telecommuting allowance"*), whereas pure dense vector search struggles with exact policy IDs (`SEC-2026-V2`), incident severity codes (`SEV-1`), or exact statutory numerals.
3. **LLM Hallucination & Unverifiable Provenance:** Unconstrained generative chatbots extrapolate missing policy clauses without inline `[source, p.X]` evidence, creating unacceptable legal and compliance exposure in HR, Security, and Finance domains.
4. **Access-Control Leakage & Single-Query Limitations:** An open vector index risks returning executive/finance policy chunks to standard employees or engineering contractors, while basic single-turn QA chatbots cannot synthesize multi-document executive summaries, structured conflict-comparison matrices, or exportable `.docx` deliverables.

### 1.4 Objectives of the System

To eliminate these failure modes, I established six concrete engineering objectives mapped directly across the 14 project modules:

1. **Zero-Key Local Transformer Embeddings & Single Database Consolidation:** Replace external-key-bound embeddings and legacy SQLite/Chroma prototypes with local **384-dimensional `sentence-transformers/all-MiniLM-L6-v2`** embeddings persisted alongside metadata, RBAC fields, feedback, conversations, cache, and benchmark metrics inside a single **PostgreSQL 16 + pgvector** ACID database managed by **Alembic**.
2. **Structure-Preserving Multi-Format Document Ingestion:** Build a dual-pass ingestion engine using **PyMuPDF (`fitz`)** for fast page-by-page text and rich PDF metadata extraction (`title`, `author`, `subject`, `creation_date`, `page`, `page_count`), paired with **`pdfplumber`** to extract intact tables as Markdown chunks (`content_type="table"`), plus **`python-docx`**, Markdown, and plain text ingestion.
3. **RBAC-Safe Hybrid Retrieval with Cross-Encoder Neural Reranking:** Enforce JWT-authenticated role and department filters directly inside SQL `WHERE` clauses before scoring, fuse `pgvector` cosine HNSW similarity with corpus-cached **`rank-bm25`** lexical search via **Reciprocal Rank Fusion (RRF, k = 60)**, and refine top candidates with a Cross-Encoder neural reranker (`ms-marco-MiniLM-L-6-v2`).
4. **Bounded Agentic Workflows for Enterprise Deliverables:** Extend **LangGraph** state orchestration (`AGENT_MAX_STEPS=4`) to route between **Multi-Turn QA (with adaptive query rewrite)**, **Multi-Document Summarization**, **Side-by-Side Comparison & Conflict Detection**, and **Executive Word Report (`.docx`) Drafting**, gated by strict grounding checks.
5. **Human-in-the-Loop UI, Quantitative RAGAS Benchmarking & Power BI Governance:** Deliver a five-tab **Streamlit** workspace featuring expandable Source Evidence previews and grounded/unsupported badges, 👍/👎 feedback persisted to PostgreSQL, a multi-configuration **RAGAS `--sweep`** CLI tracking **Unsupported Claim Rate (%)**, interactive **Jupyter notebooks**, and **Power BI** CSV/PostgreSQL executive dashboards.
6. **Containerized Production Reproducibility & Automated Verification:** Package FastAPI (`:8000`), Streamlit (`:8501`), and `pgvector:pg16` inside `Dockerfile` + `docker-compose.pgvector.yml` and validate every subsystem through automated **pytest** regression suites.

### 1.5 Scope & Boundaries of the Project

| In Scope (Implemented) | Out of Scope (Boundary / Future Release) |
| :--- | :--- |
| Native text PDFs (`fitz` + `pdfplumber`), Word `.docx` (`python-docx`), `.md`, and `.txt` files | Scanned image-only PDFs requiring external OCR engines (Tesseract/PaddleOCR) |
| Local HuggingFace embeddings (`all-MiniLM-L6-v2`, 384-dim) and optional OpenAI provider | Fine-tuning custom domain foundation LLMs from scratch (LoRA/QLoRA training) |
| Single unified PostgreSQL 16 + pgvector schema across all 8 application tables | Multi-node Kubernetes cluster autoscaling or distributed Milvus/Qdrant sharding |
| JWT bearer authentication (`employee`, `manager`, `admin`) + PostgreSQL-backed rate limiting (`rate_limit_counters`) | Live corporate Active Directory / Okta SAML Single Sign-On federation |
| Bounded LangGraph workflows (`qa`, `summarize`, `compare`, `draft_report`) with `max_steps=4` | Unbounded autonomous agent loops executing arbitrary external web/code tools |
| Offline/online RAGAS sweep CSV/PostgreSQL export + Power BI DAX instructions | Hosted Microsoft Power BI Service workspace auto-provisioning |

---

## Chapter 2: System Study, Mathematical Foundations & Project Timeline

### 2.1 Existing Systems & Organizational Gaps

Prior to this adaptation, typical academic RAG prototypes and initial baseline pipelines suffer from fragmented infrastructure and brittle defaults:

- **Hardcoded External Dependencies:** Relying solely on `OpenAIEmbeddings` (1536 dimensions) blocked offline development, incurred recurring embedding API fees during corpus re-indexing, and prevented zero-key execution of startup smoke tests.
- **Disjointed Vector Storage:** Using standalone ChromaDB or SQLite vector files separate from relational metadata required brittle dual-writes, lacked ACID transactions when ingestion failed midway, and made SQL-level RBAC joins impossible.
- **Unstructured Chunking:** Naive `pypdf` loaders stripped PDF document titles/creation metadata and chopped Markdown/PDF tables mid-row when character windows exceeded chunk limits.
- **QA-Only Endpoints:** Existing endpoints answered isolated questions (`POST /ask`) but lacked dedicated, multi-document workflows to produce executive briefs, compliance deltas, or downloadable `.docx` deliverables.
- **Blind Evaluation & Static UI:** Without tracking **Unsupported Claim Rate (%)**, automated configuration sweeps, human 👍/👎 feedback loops, or chunk-level evidence cards, teams could not empirically prove whether hybrid search or neural reranking improved grounding over plain dense retrieval.

### 2.2 Proposed Enterprise RAG Architecture Overview

The **Enterprise Intelligent Knowledge Assistant** transforms static enterprise documents into a cited, permission-aware decision support platform organized across five architectural layers:

1. **Ingestion & Structure Layer (`app/ingestion/`):** Reads `.pdf`, `.docx`, `.md`, and `.txt` inputs, runs SHA-256 deduplication (`documents` table), extracts rich metadata (`title`, `author`, `subject`, `creation_date`, `page`, `page_count`, `paragraph_count`), infers default department and classification tags from filenames, preserves intact Markdown tables (`content_type="table"`), and chunks narrative prose via recursive token-aware windows (`900` chars / `150` overlap by default).
2. **Storage, Caching & RBAC Layer (`app/retrieval/`, `app/cache/`, `app/conversation/`, `app/feedback/`):** Persists normalized records across **8 PostgreSQL + pgvector tables** via `psycopg` connection pooling and `alembic` migrations. Semantic answer caching keys cached hits strictly on normalized role, department, clearance level, and `context_hash` (SHA-256 fingerprint of active visible document hashes) so uploaded updates never serve stale cached answers.
3. **Hybrid Retrieval & Neural Reranking Engine (`hybrid_search.py`, `bm25_cache.py`, `reranker.py`):** Pre-filters chunk visibility by the authenticated user's JWT claims (`departments`, `max_access_level`), runs parallel HNSW cosine search (`vector(384)`) and corpus-version-invalidated `rank-bm25` lexical scoring, merges rankings via RRF (`k = 60`), and applies Cross-Encoder pairwise scoring.
4. **Bounded LangGraph Agent Layer (`app/graph/`):** `route_intent` inspects `task_type` (`qa`, `summarize`, `compare`, `draft_report`), initializes `step_count = 0`, enforces `AGENT_MAX_STEPS = 4`, executes the selected synthesis/retrieval graph, verifies every output via `grounding_check`, and emits `workflow_steps` for audit transparency.
5. **Presentation, Analytics & Deployment Layer (`streamlit_app.py`, `tests/run_evaluation.py`, `notebooks/`, `powerbi/`, Docker):** Delivers an interactive 5-tab UI, RAGAS parameter sweeps, PCA/cosine EDA plots, Power BI DAX KPI schemas, and a 3-container Docker Compose stack.

### 2.3 Comparative Analysis: Naive RAG vs. Proposed Assistant

| Evaluation Dimension | Naive / Baseline RAG Prototype | Proposed Enterprise Intelligent Knowledge Assistant |
| :--- | :--- | :--- |
| **Document Parsing** | `pypdf` raw string dump; broken tables; minimal metadata | **PyMuPDF (`fitz`)** + secondary **`pdfplumber`** Markdown tables (`content_type="table"`) + `.docx` core metadata |
| **Vector Embeddings** | Cloud-only OpenAI `text-embedding-3-small` (`1536-dim`) | Default local **HuggingFace `all-MiniLM-L6-v2` (`384-dim`)**, normalized L2, switchable via `.env` |
| **Database Architecture** | Split SQLite / Chroma files; non-transactional updates | Single unified **PostgreSQL 16 + pgvector (`HNSW`)** with **8 Alembic-versioned tables** |
| **Search Strategy** | Vector similarity only (`top_k`) | **Hybrid Vector + Cached `rank-bm25`** fused with **RRF (k = 60)** + **Cross-Encoder Reranker** |
| **Security & Multi-Tenancy** | None or post-retrieval filtering | **JWT auth**, per-user/IP **Rate Limiting**, pre-retrieval SQL **RBAC** (`public` < `internal` < `confidential`) |
| **Semantic Cache Safety** | Risk of cross-department leakage & stale policy hits | Keyed by **RBAC signature** + **`context_hash`** + cosine similarity (`>= 0.94`) |
| **Agentic Capabilities** | Single-turn Q&A only | **Bounded LangGraph (`max_steps=4`)**: QA + Rewrite, Multi-Doc Summarize, Conflict Compare, `.docx` Report |
| **Evaluation & BI Analytics** | Manual visual inspection | Automated **RAGAS `--sweep`** (`eval_runs` SQL + CSV), **Unsupported Claim Rate (%)**, **Jupyter**, **Power BI** |

### 2.4 Mathematical & Information Retrieval Formulations

1. **L2-Normalized Dense Cosine Similarity (384-dim):**  
   HuggingFace `HuggingFaceEmbeddings` is configured with `encode_kwargs={"normalize_embeddings": True}` so each vector `v` in `R^384` satisfies `||v||_2 = 1.0`. Inside PostgreSQL `pgvector`, cosine distance (`<=>`) maps monotonically to inner product similarity:
   > `sim_cosine(q, c) = 1 - (q <=> c) = sum_{i=1}^{384} (q_i * c_i) / (||q||_2 * ||c||_2)`

2. **Reciprocal Rank Fusion (RRF, `k = 60`):**  
   To merge heterogeneous dense similarity scores (`rank_vec(d)`) and unbounded `rank-bm25` TF-IDF scores (`rank_bm25(d)`) without score-scale distortion, `app/retrieval/hybrid_search.py` computes rank-based fusion:
   > `Score_RRF(d) = 1 / (k + rank_vec(d)) + 1 / (k + rank_bm25(d))`, with smoothing constant `k = 60`.

3. **Context-Hash Cache Invalidation Fingerprint:**  
   Whenever any document visible to a role/department scope is uploaded, updated, or deleted, `compute_context_hash(hashes)` computes a deterministic SHA-256 digest over the sorted `file_hash` values of accessible documents. Cached entries in `query_cache` match only if both `sim_cosine(q, q_cached) >= cache_similarity_threshold` (default `0.94`) AND `context_hash == active_context_hash`.

4. **Unsupported Claim Rate (%) Metric:**  
   Computed in `app/evaluation/runner.py` across evaluation queries (`N`) to quantify hallucination exposure:
   > `Unsupported_Claim_Rate (%) = (Count(grounded == False OR faithfulness < 0.70) / N) * 100`

### 2.5 Technology Stack Justification

| Layer | Technologies Used | Key Versions (`requirements.txt` / `.venv`) | Architectural Rationale |
| :--- | :--- | :--- | :--- |
| **API & ASGI Runtime** | FastAPI, Uvicorn, Pydantic v2 | `fastapi==0.136.3`, `uvicorn==0.34.0`, `pydantic-settings==2.7.1` | Async streaming (SSE), strict request schemas, automatic OpenAPI `/docs` UI |
| **Document Parsing** | PyMuPDF (`fitz`), `pdfplumber`, `python-docx` | `pymupdf>=1.24.0`, `pdfplumber>=0.11.4`, `python-docx>=1.1.2` | Fast PDF text + metadata via `fitz`; intact Markdown tables via `pdfplumber` |
| **Transformers & ML** | Sentence-Transformers, LangChain-HF, PyTorch, Scikit-learn | `transformers>=4.44.0`, `torch>=2.2.0`, `scikit-learn>=1.5.0` | Offline/free 384-dim embeddings & local MS-MARCO cross-encoder reranking |
| **Agent Orchestration** | LangGraph, LangChain Core, Tenacity | `langgraph==0.2.60`, `langchain==0.3.14`, `tenacity>=9.0.0` | Deterministic stateful cycles (`route_intent`, `grade`, `rewrite`, bounded `max_steps`) |
| **Database & Migration** | PostgreSQL 16, `pgvector`, `psycopg` v3, Alembic | `pgvector==0.3.6`, `psycopg==3.2.3`, `alembic==1.20.1` | Single ACID relational + HNSW vector store without dual-DB synchronization bugs |
| **Lexical & Evaluation** | `rank-bm25`, RAGAS, Pandas, NumPy, Matplotlib, Seaborn | `rank-bm25==0.2.2`, `ragas>=0.4.0`, `pandas>=2.2.0` | Hybrid sparse-dense fusion, quantitative RAGAS benchmarking, notebook EDA charts |
| **UI & Deployment** | Streamlit, Docker, Docker Compose | `streamlit>=1.41.0` (`1.58.0` in `.venv`), Docker `pg16` | Interactive 5-tab enterprise portal & one-command 3-container orchestration |

### 2.6 Hardware & Software Specifications

#### Minimum & Recommended Hardware
- **Processor:** 64-bit x86_64 multi-core CPU (Intel Core i5 / AMD Ryzen 5 or higher recommended for PyTorch inference)
- **Memory (RAM):** 8 GB minimum; **16 GB RAM recommended** (supports simultaneous Sentence Transformer `all-MiniLM-L6-v2` weights, `ms-marco-MiniLM-L-6-v2` cross-encoder, PostgreSQL HNSW cache, and FastAPI + Streamlit servers)
- **Storage:** At least **5 GB free SSD space** (Python virtual environment + HuggingFace model cache + Docker images)
- **GPU (Optional):** NVIDIA CUDA-compatible GPU accelerates local Transformer batch inference (`torch`), though CPU execution runs smoothly on enterprise document workloads

#### Software & Environment Stack
- **Operating System:** Windows 10/11 (development environment) or Linux (`python:3.11-slim` Docker production containers)
- **Python Runtime:** Python **3.11+** (verified locally via project `.venv`)
- **Database Engine:** PostgreSQL **16** with `pgvector` extension (`pgvector/pgvector:pg16`)
- **BI & Visualization Client:** Microsoft **Power BI Desktop** (connects to PostgreSQL `eval_runs` / `user_feedback` / `documents` or `tests/eval_reports/eval_results.csv`)
- **Version Control & CI:** Git, GitHub Actions (`.github/workflows/ci.yml`)

### 2.7 Detailed Project Timeline, Schedule & Concrete Dates (`14 Sep 2026 – 11 Dec 2026`)

The project was planned and executed systematically as an individual capstone across **13 calendar weeks** spanning **14 September 2026 to 11 December 2026**, comprising **75 academic working days** (structured across an initial problem-study phase followed by all 8 engineering milestones and formal Parul University / Brainybeam review checkpoints).

![Major Project Implementation Timeline and Milestones](../diagrams/fig_2_1_project_timeline.png)
*Figure 2.1: Major Project Implementation Timeline & Milestones (14 Sep 2026 – 11 Dec 2026 | 75 Working Days)*

#### Table 2.3: Master Phase & Milestone Schedule with Calendar Dates

| Phase / Milestone | Activity Description & Key Deliverables | Start Date | End Date | Working Days | Gate / Status |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Phase 1: Problem Study & Literature Survey** | Enterprise RAG gap analysis, 14-module specification breakdown with Brainybeam Info-Tech, architecture & stack selection | `14 Sep 2026` | `23 Sep 2026` | **8** | Completed |
| **Phase 2 (Milestone 1): SRS, Config & Env Cleanup** | `.env.example` SQLite removal, `app/config.py` Pydantic validation (`EMBEDDING_PROVIDER`, `AGENT_MAX_STEPS`), `requirements.txt`, SRS prep & **Review 1** | `24 Sep 2026` | `05 Oct 2026` | **10** | Completed (`Review 1: 05 Oct`) |
| **Phase 3 (Milestone 2): System Design & Ingestion Loaders** | UML Use-Case, Activity, Sequence, DFD, 8-table ERD diagrams; `app/ingestion/loaders.py` (`fitz` + `pdfplumber` tables + `.docx` metadata) | `04 Oct 2026` | `15 Oct 2026` | **9** | Completed |
| **Phase 4 (Milestone 3): Embeddings, pgvector & Retrieval** | `app/llm.py` (`all-MiniLM-L6-v2` 384-dim), `0001_initial_schema.py` alignment, HNSW + RBAC SQL filter, RRF (`k=60`) + Cross-Encoder + context-hash cache | `16 Oct 2026` | `28 Oct 2026` | **11** | Completed |
| **Phase 5 (Milestone 4): Agentic LangGraph & API Routes** | `RagState` extension (`task_type`, `max_steps=4`), `route_intent`, `summarize`, `compare`, `draft_report` + `.docx` builder, 3 FastAPI routes & **Review 2** | `29 Oct 2026` | `09 Nov 2026` | **10** | Completed (`Review 2: 09 Nov`) |
| **Phase 6 (Milestone 5): Streamlit 5-Tab UI & Feedback** | UI rebranding, expandable Source Evidence cards, Grounded badges, 👍/👎 `/feedback` loop, Summarize/Compare/Report tab, Power BI CSV export | `10 Nov 2026` | `19 Nov 2026` | **9** | Completed |
| **Phase 7 (Milestones 6 & 8): RAGAS Sweep, Notebooks & Power BI** | `0003_add_eval_runs.py` migration, `run_evaluation.py --sweep`, Unsupported Claim Rate, EDA & RAGAS notebooks, `powerbi/README.md` DAX specs | `20 Nov 2026` | `30 Nov 2026` | **9** | Completed |
| **Phase 8 (Milestone 7): Docker, 73-Test QA & Final Report** | `Dockerfile` & 3-service `docker-compose.pgvector.yml`, 73 `pytest` regression tests, Brainybeam Company Eval, **Final Report & Review 3** | `01 Dec 2026` | `11 Dec 2026` | **9** | Completed (`Final: 11 Dec`) |
| **Total Engineering Effort** | **End-to-End Delivery Across 14 Modules & 8 Milestones** | **`14 Sep 2026`** | **`11 Dec 2026`** | **75** | **100% Complete** |

#### Table 2.4: Granular Week-by-Week Development & Progress Tracker

| Week | Calendar Dates | Planned Engineering Activities & Outputs | Milestone Reference |
| :---: | :--- | :--- | :--- |
| **Week 1** | `14 Sep – 19 Sep 2026` | Kick-off with Brainybeam External Guide; literature review on hybrid RAG, RRF, and RAGAS; local Python 3.11 environment initialization | Phase 1 |
| **Week 2** | `21 Sep – 26 Sep 2026` | Deep audit of baseline codebase; dependency graph mapping; updating `requirements.txt` (`pymupdf`, `langchain-huggingface`, `transformers`, `torch`, `scikit-learn`) | Phase 1 / M1 |
| **Week 3** | `28 Sep – 03 Oct 2026` | Cleanup of `.env.example` (removed stale SQLite keys); refactored `app/config.py` (`assert_production_ready()` local-provider logic); drafted System Requirements Specification | M1 |
| **Week 4** | `05 Oct – 10 Oct 2026` | **Review 1 Checkpoint (`05 Oct 2026`)**; designed Use-Case, Activity, and Sequence workflows; drafted initial `fitz` extraction prototype in `app/ingestion/loaders.py` | M1 / M2 |
| **Week 5** | `12 Oct – 17 Oct 2026` | Finalized dual-pass PDF loader (`fitz` text/metadata + `pdfplumber` intact Markdown tables) and `.docx` core property capture; drew DFD and ERD schemas; began HF embeddings | M2 / M3 |
| **Week 6** | `19 Oct – 24 Oct 2026` | Implemented cached `HuggingFaceEmbeddings` (`all-MiniLM-L6-v2`) in `app/llm.py`; aligned `vector(384)` in `0001_initial_schema.py`, `vector_store.py`, and `query_cache.py` | M3 |
| **Week 7** | `26 Oct – 31 Oct 2026` | Verified hybrid `rank-bm25` + `pgvector` HNSW RRF (`k=60`) & Cross-Encoder reranking; extended `RagState` (`task_type`, `selected_sources`, `max_steps=4`) in `app/graph/state.py` | M3 / M4 |
| **Week 8** | `02 Nov – 07 Nov 2026` | Implemented `route_intent`, `summarize_documents`, `compare_documents`, `draft_report`, `.docx` generator (`app/reporting.py`), and 3 FastAPI routes in `app/main.py` | M4 |
| **Week 9** | `09 Nov – 14 Nov 2026` | **Review 2 Mid-Term Demo (`09 Nov 2026`)**; refactored `streamlit_app.py` with Source Evidence previews, Grounded badges, and interactive 👍/👎 feedback widget | M4 / M5 |
| **Week 10** | `16 Nov – 21 Nov 2026` | Built Summarize/Compare/Draft Report tab in Streamlit (with `.md` & `.docx` downloads) + Power BI feedback CSV export; authored `0003_add_eval_runs.py` migration | M5 / M6 |
| **Week 11** | `23 Nov – 28 Nov 2026` | Added `--sweep`, `--mode`, `--top-k`, Unsupported Claim Rate, and Postgres persistence to `tests/run_evaluation.py`; created Jupyter Notebooks `01` & `02` | M6 / M8 |
| **Week 12** | `30 Nov – 05 Dec 2026` | Authored `powerbi/README.md` (DAX & KPIs); built multi-service `Dockerfile` & `docker-compose.pgvector.yml`; expanded `tests/test_milestones.py` (22 new tests) | M8 / M7 |
| **Week 13** | `07 Dec – 11 Dec 2026` | **Brainybeam Industry Evaluation (`07 Dec 2026`)**; ran full 73-test `pytest`, Alembic `--sql`, notebook & live Streamlit checks; finalized report & `.docx` for **Review 3 (`11 Dec 2026`)** | M7 / Final QA |

#### Table 2.5: Formal Evaluation & Review Milestones

| Checkpoint | Target Date | Evaluators | Verified Artifacts Reviewed |
| :--- | :--- | :--- | :--- |
| **Review 1 — Synopsis & SRS Approval** | `05 Oct 2026` | Parul University Faculty Coordinator | Problem definition, 14-module scope, `app/config.py`, `requirements.txt`, DB plan |
| **Review 2 — Mid-Term Architecture Demo** | `09 Nov 2026` | Internal Faculty & External Mentor (Mr. Sagar Jasani) | PyMuPDF + table ingestion, 384-dim `all-MiniLM-L6-v2`, HNSW+BM25 RRF, LangGraph `route_intent` & 3 agent endpoints |
| **External Company Evaluation** | `07 Dec 2026` | Mr. Sagar Jasani (Brainybeam Info-Tech PVT LTD) | Full 5-tab Streamlit portal, RAGAS `--sweep`, EDA & Benchmark notebooks, Power BI DAX guide, Docker Compose |
| **Final Review 3 & Thesis Submission** | `11 Dec 2026` | Parul University Department Panel | Complete code repository, 73 passing `pytest` suite, bound Project Report & `.docx` deliverable |

---

## Chapter 3: System Analysis & Requirement Specification

### 3.1 Stakeholder Analysis

| Role / Persona | System Interactions | Primary Information Needs | Access Scope (`app/access/rbac.py`) |
| :--- | :--- | :--- | :--- |
| **`employee` / Standard User** | Queries company handbooks, leave rules, product FAQs; submits 👍/👎 ratings | Accurate cited answers, readable evidence snippets | Departments `{"hr", "product", "all"}`; `public` (`0`) clearance |
| **`hr_staff` / `support_agent`** | Queries internal departmental policies (`hr` or `product`) | Domain SOPs, benefit procedures, support runbooks | Specific dept (`hr` or `product`); up to `internal` (`1`) |
| **`hr_manager` / `security_engineer`** | Summarizes policies, compares handbook revisions, drafts `.docx` briefs | Cross-document conflict tables, executive & audit summaries | `hr`/`all` (`confidential` `2`) or `security`/`all` (`restricted` `3`) |
| **`admin` (Administrator)** | Uploads/replaces docs, monitors ingest jobs, reviews `/cache/stats` & `/feedback` | Ingestion throughput, failure triage, latency & cache telemetry | Department `{"all"}`; full `restricted` (`3`) clearance |
| **ML / Data Analyst** | Executes `--sweep` RAGAS runs, runs Notebooks `01`/`02`, builds Power BI reports | Chunk similarity clusters, Unsupported Claim Rate, latency vs. recall | Local PostgreSQL / CSV read access + CLI benchmarking |

### 3.2 Feasibility Study

1. **Technical Feasibility:** Verified directly within this workspace using open-source, production-tested Python libraries: `FastAPI`, `PostgreSQL 16 + pgvector`, `PyMuPDF`, `pdfplumber`, `sentence-transformers/all-MiniLM-L6-v2`, `LangGraph`, `Streamlit`, and `Docker Compose`. Defaulting to local 384-dim embeddings eliminates external embedding vendor lock-in while remaining configurable to OpenAI-compatible endpoints via `.env`.
2. **Operational Feasibility:** Non-technical staff interact with an intuitive 5-tab Streamlit web application requiring zero SQL or terminal commands—simply selecting files, clicking **Summarize Selected** / **Compare Selected**, inspecting source snippets, or downloading `.docx` briefs.
3. **Economic Feasibility:** All core engines (FastAPI, Streamlit, PostgreSQL+pgvector, PyMuPDF, HuggingFace Sentence Transformers, `rank-bm25`, scikit-learn, Matplotlib/Seaborn) carry permissive open-source licenses with zero runtime software licensing cost.
4. **Security & Legal Feasibility:** Pre-retrieval SQL RBAC filters guarantee unauthorized chunks never enter the LLM context window; SHA-256 `context_hash` keys isolate semantic caches across roles and policy updates; JWT expiration (`HS256`) and sliding-window rate limits prevent token abuse and API exhaustion.
5. **Schedule Feasibility:** Dividing the project into 8 incremental milestones across 75 working days (`14 Sep – 11 Dec 2026`) enabled continuous regression verification (`pytest` + CI) after each milestone rather than risky big-bang integration at semester end.

### 3.3 Functional Requirements Specification

| Req. ID | Module Area | Requirement Statement |
| :--- | :--- | :--- |
| `FR-01` | Config & Env | System must load typed environment parameters from `.env` via `pydantic-settings` and require OpenAI keys only when OpenAI providers are explicitly selected. |
| `FR-02` | Ingestion | System must extract PDF text/metadata via `fitz`, intact tables via `pdfplumber`, and `.docx` core metadata via `python-docx`. |
| `FR-03` | Async Pipeline | Background document ingestion must deduplicate via SHA-256 file hash and update `ingest_jobs` state cleanly (`pending -> processing -> succeeded/failed`). |
| `FR-04` | Embeddings | System must compute normalized 384-dim vectors locally via `sentence-transformers/all-MiniLM-L6-v2` without cloud calls by default. |
| `FR-05` | Storage | System must store chunks (`vector(384)`), documents, cache, feedback, conversations, rate limits, and evaluation runs in PostgreSQL. |
| `FR-06` | Security & RBAC | Protected routes must authenticate JWT Bearer tokens and enforce role clearance inside SQL retrieval and semantic cache matching. |
| `FR-07` | Hybrid Search | Retrieval must combine `pgvector` HNSW cosine similarity and cached `rank-bm25` using RRF (`k = 60`), followed by optional neural Cross-Encoder reranking. |
| `FR-08` | Agentic QA | LangGraph workflow must validate context relevance, perform bounded query rewrite (up to `max_steps=4`), verify grounding, and stream tokens over SSE. |
| `FR-09` | Agent Deliverables | System must expose `/documents/summarize`, `/documents/compare`, and `/documents/draft-report` with optional downloadable `.docx` generation. |
| `FR-10` | Multi-Turn Chat | System must store and reload recent `conversations` turns (up to `MAX_HISTORY_TURNS = 6`) scoped by `owner_subject`. |
| `FR-11` | Human Feedback | Users must submit 👍 (`"positive"`) / 👎 (`"negative"`) ratings and comments linked to question/answer/sources and export CSV logs for BI analysis. |
| `FR-12` | Streamlit Portal | Frontend must expose 5 cohesive tabs including Source Evidence cards and Grounded/Unsupported badges. |
| `FR-13` | RAGAS Evaluation | Evaluation harness must run configurable `--mode` / `--top-k` / `--sweep` runs, calculate Unsupported Claim Rate, and persist CSV + SQL rows. |
| `FR-14` | Analytics & Deploy | Repository must include EDA/RAGAS Jupyter notebooks, Power BI DAX guide, and a 3-service `docker-compose.pgvector.yml` configuration. |

### 3.4 Non-Functional Requirements Specification

- **Security & Zero Data Leakage:** Cross-department isolation enforced before LLM prompting via JSONB PostgreSQL predicates (`(metadata_json->>'department') = ANY(...)` and `(metadata_json->>'access_level') = ANY(...)` generated by `_build_pgvector_where()` from `AccessFilter` in `app/access/rbac.py`). No API keys or secrets are hardcoded anywhere in Python or Docker configuration.
- **Fault Tolerance & Resilience:** External model API calls utilize `tenacity` exponential backoff retries; database queries execute on managed connection pools with clean health checks (`GET /health` returns DB + vector extension readiness).
- **Performance & Caching:** In-memory corpus-versioned BM25 caching avoids re-tokenizing on every request; `query_cache` short-circuits repeat identical/paraphrased queries within valid RBAC + `context_hash` scopes.
- **Testability & Code Quality:** Deterministic mocking protocols allow 73 unit and integration tests (`pytest tests/ -v`) to validate auth, RBAC, loaders, vector math, agent routing, UI components, and evaluation exports without requiring external paid API calls in CI.

### 3.5 Role-Based Access Control (RBAC) Policies (`app/access/rbac.py`) & JWT Claims

RBAC enforces both **department isolation** and **four-tier hierarchical security clearance** (`0: public` -> `1: internal` -> `2: confidential` -> `3: restricted`), driven by JWT bearer claims (`sub`, `domain`, `actions[]` containing `"read:public"`, `"read:internal"`, `"read:confidential"`, `"read:restricted"`, and `exp`):

| Role (`ROLE_POLICIES`) | Allowed Departments | Maximum Access Level (`ACCESS_LEVELS`) | Typical Enterprise Assignment |
| :--- | :--- | :--- | :--- |
| **`admin`** | `{"all"}` | `3` (`restricted`) | Platform administrators managing ingestion, feedback exports, and audit |
| **`security_engineer`** | `{"security", "all"}` | `3` (`restricted`) | InfoSec engineers reading security policies and incident runbooks |
| **`hr_manager`** | `{"hr", "all"}` | `2` (`confidential`) | HR leads generating policy summaries, comparisons, and `.docx` reports |
| **`hr_staff`** | `{"hr"}` | `1` (`internal`) | HR coordinators querying internal benefits and leave SOPs |
| **`support_agent`** | `{"product"}` | `1` (`internal`) | Customer support specialists querying product release notes and FAQs |
| **`employee`** | `{"hr", "product", "all"}` | `0` (`public`) | General staff restricted to `public` tiers across allowed departments |
| **`anonymous`** | `{"all"}` | `0` (`public`) | Default fallback policy for any unrecognized role |

During document ingestion (`infer_document_metadata(filename)`), metadata tags are assigned deterministically by filename prefix (with fallback `department="general"`, `access_level="internal"`, overridable on upload):
- Prefix `hr_` -> department `"hr"`, access level `"confidential"` (`2`)
- Prefix `security_` or `incident_` -> department `"security"`, access level `"restricted"` (`3`)
- Prefix `product_` -> department `"product"`, access level `"public"` (`0`)
- Prefix `finance_` -> department `"finance"`, access level `"confidential"` (`2`)

### 3.6 Detailed Specification of All 14 Project Modules

| Mod # | Module Name | Core Files | Detailed Functionality |
| :---: | :--- | :--- | :--- |
| **1** | Config, Env & Deps | `app/config.py`, `.env.example`, `requirements.txt` | Typed `pydantic-settings`; `huggingface` vs `openai` embedding toggle; `AGENT_MAX_STEPS=4`; key checks |
| **2** | Document Loaders & Chunking | `app/ingestion/loaders.py`, `chunking.py` | PyMuPDF (`fitz`) primary text + metadata; `pdfplumber` Markdown table preservation; `.docx` core metadata; chunk splitter |
| **3** | Async Ingestion Pipeline | `app/ingestion/pipeline.py`, `document_store.py` | Background `ingest_jobs`, SHA-256 dedup, corpus version bumping, stale stuck-job reaper on startup |
| **4** | Transformer Embeddings | `app/llm.py` | `@lru_cache` HuggingFace `all-MiniLM-L6-v2` (384-dim, normalized L2) + optional OpenAI embeddings + Chat LLM factory |
| **5** | PostgreSQL + pgvector Store | `app/retrieval/vector_store.py`, `alembic/` | Single ACID DB with HNSW vector index, source-scoped fetch (`fetch_chunks_by_sources`), 3 Alembic migrations |
| **6** | Auth, RBAC & Rate Limit | `app/auth/*`, `app/access/rbac.py` | HS256 JWT mint/verify, SQL pre-filter clause builder, sliding-window Postgres rate limiter |
| **7** | Hybrid Search & Reranking | `hybrid_search.py`, `bm25_cache.py`, `reranker.py` | Cosine HNSW + corpus-cached `rank-bm25` merged via RRF (`k=60`); Cross-Encoder (`ms-marco-MiniLM-L-6-v2`) / Cohere |
| **8** | Context-Hash Semantic Cache | `app/cache/query_cache.py` | Role/dept/clearance/`context_hash`-keyed 384-dim semantic cache (`sim >= 0.94`) with `hit_count` telemetry |
| **9** | LangGraph QA & Citations | `app/graph/state.py`, `nodes.py`, `workflow.py`, `streaming.py` | Adaptive `query_router`, evidence grading, bounded rewrite loop, `grounding_check`, SSE streaming `/ask/stream` |
| **10** | Summarize & Compare Agent | `app/graph/nodes.py`, `app/main.py` | Bounded multi-doc summarization (`POST /documents/summarize`) & side-by-side comparison/conflict matrix (`/documents/compare`) |
| **11** | Executive Report Drafting | `app/graph/nodes.py`, `app/reporting.py`, `app/main.py` | Structured Markdown + base64 downloadable Word (`.docx`) synthesis via `POST /documents/draft-report` |
| **12** | 5-Tab Streamlit Portal | `streamlit_app.py` | Upload, Library, Ask Questions (evidence cards + grounded badge + 👍/👎), Agent Workbench, Feedback CSV & Debug |
| **13** | RAGAS Sweep & Eval Storage | `tests/run_evaluation.py`, `app/evaluation/runner.py`, `0003_add_eval_runs.py` | Computes Faithfulness, Answer Relevancy, Precision, Recall, Unsupported Claim Rate (%), Latency; `--sweep` CLI -> CSV + SQL |
| **14** | Notebooks, Power BI & Docker | `notebooks/01*.ipynb`, `02*.ipynb`, `powerbi/README.md`, `Dockerfile`, `docker-compose.pgvector.yml` | Chunk PCA/heatmap EDA, RAGAS grouped bar visualizers, Power BI DAX KPI recipes, 3-container orchestration |

---

## Chapter 4: System Design & Database Architecture

### 4.1 Key Architectural Design Rationale

1. **Why Unified PostgreSQL + pgvector Instead of Hybrid SQLite + ChromaDB?**  
   In enterprise governance, separating relational metadata from vector indexes introduces synchronization drift: deleting a policy file or changing its classification level risks leaving stale vectors exposed in Chroma. Housing all 8 tables inside a single PostgreSQL 16 instance enables **atomic transactional ingestion**, foreign-key cascade deletes (`ON DELETE CASCADE` on `chunks`), zero network hops for SQL-side RBAC filtering prior to HNSW similarity evaluation, and native Power BI SQL connectivity.
2. **Why Dual-Pass PyMuPDF + `pdfplumber` Instead of Single-Pass `pypdf`?**  
   PyMuPDF (`fitz`) reads text blocks and document catalog headers (`title`, `author`, `subject`, `creation_date`) at high speed, whereas `pdfplumber` excels at boundary-box table extraction. Keeping `pdfplumber` strictly as a secondary pass producing dedicated `content_type="table"` chunks allows `chunk_documents()` to skip splitting structured tables so financial tiers and compliance matrices remain intact inside LLM prompts.
3. **Why Context-Hash Validation on Semantic Query Cache?**  
   Pure semantic query caches serve dangerously outdated answers immediately after a new HR or Security policy is uploaded. Computing a deterministic SHA-256 fingerprint (`context_hash`) over the sorted `file_hash` list of active documents visible to the user's RBAC scope automatically bypasses obsolete cached rows the millisecond corpus versions change—without invalidating unrelated departments' caches.
4. **Why Bounded LangGraph State Machines (`AGENT_MAX_STEPS = 4`)?**  
   Unbounded agentic loops can spiral into infinite retrieval retries, ballooning token spend and API latency. By explicitly incrementing `step_count` in every LangGraph transition and halting traversal when `step_count >= max_steps`, the assistant guarantees predictable response bounds under production SLAs.

### 4.2 Use Case Modeling (`UC-01` to `UC-09`)

![Enterprise Role-Based Use Case Diagram](../diagrams/fig_3_1_use_case.png)
*Figure 3.1: Role-Based Enterprise Use Case Diagram Showing RBAC Boundaries and Automated Subsystem Interactions*

| Use Case ID | Name | Primary Actor(s) | Summary Flow & Verification Condition |
| :--- | :--- | :--- | :--- |
| **`UC-01`** | JWT Bearer Authentication | All Users | Client supplies an HS256 JWT encoding `sub`, `domain`, and `actions` (`read:public`..`read:restricted`); `app/auth/jwt.py` validates signature + `exp` and constructs `AccessFilter`. |
| **`UC-02`** | Document Upload & Ingestion | Admin, Privileged Roles | User uploads `.pdf`/`.docx`/`.md`/`.txt` via `POST /documents/upload` (or triggers `/documents/ingest-samples`); SHA-256 deduplication runs and worker stores text + intact Markdown tables + `vector(384)` embeddings. |
| **`UC-03`** | Ask Cited Questions | All Authenticated Users | System classifies query complexity, checks RBAC-scoped `query_cache`, runs HNSW+BM25 RRF (`k=60`) + Cross-Encoder rerank, streams tokens over `/ask/stream` with `[source, p.X]` citations and evidence cards. |
| **`UC-04`** | Multi-Turn Conversational Follow-Up | All Authenticated Users | Subsequent turns supply `conversation_id`; `conversations` table injects up to 6 recent turns scoped to `owner_subject` before retrieval. |
| **`UC-05`** | Summarize Selected Documents | Authenticated Users | `POST /documents/summarize` routes via `route_intent -> summarize_documents -> grounding_check`, returning Executive Summary + cited bullet points in `AgentWorkflowResponse`. |
| **`UC-06`** | Compare Documents & Flag Conflicts | Authenticated Users (RBAC-scoped) | `POST /documents/compare` requires `>= 2` documents; generates Markdown table highlighting Similarities, Differences, and Policy Conflicts. |
| **`UC-07`** | Draft & Export Word Report | Authenticated Users (RBAC-scoped) | `POST /documents/draft-report` synthesizes retrieved chunks into structured sections and optionally generates a base64 `.docx` artifact via `python-docx`. |
| **`UC-08`** | Submit Feedback & Export BI CSV | Authenticated Users | Clicking 👍/👎 stores `"positive"`/`"negative"` rating + auto-triaged `failure_mode` via `POST /feedback`; Settings tab renders `/feedback/summary` and exports `user_feedback.csv`. |
| **`UC-09`** | Execute RAGAS Sweep & Benchmark | ML / Data Analyst | Running `python tests/run_evaluation.py --sweep` evaluates configs across metrics + Unsupported Claim Rate and saves results to CSV + `eval_runs`. |

### 4.3 Activity Diagram & Grounded Query Lifecycle

![Activity Flow for Retrieval, Reranking, Grounding, and Bounded Agent Routing](../diagrams/fig_4_1_activity.png)
*Figure 4.1: End-to-End Activity Flow Covering JWT Validation, Query Classification, Hybrid Retrieval, Bounded Rewrite, and Grounding Check*

As illustrated in **Figure 4.1**, an incoming query first validates JWT identity and sliding-window rate limits. For standard Q&A tasks routed into the retrieval pipeline, `query_router.py` evaluates query complexity using signal keywords (`compare`, `difference`, `conflict`, `summarize`, word count thresholds): complex queries trigger richer hybrid expansion and neural reranking. If retrieved evidence scores poorly during the `grade` node (`relevance` insufficient), the state executes at most one bounded `rewrite` iteration before `generate` and mandatory `grounding_check` execution.

### 4.4 Sequence Diagram — Multi-Tier Pipeline Interactions

![End-to-End Sequence Diagram Across Streamlit, FastAPI, Cache, pgvector, Cross-Encoder, and LangGraph](../diagrams/fig_4_2_sequence.png)
*Figure 4.2: Request Lifecycle Sequence Diagram Traceability Across Security, Cache, Hybrid Search, and Streaming Response Layers*

**Figure 4.2** highlights strict defense-in-depth ordering:
1. Client transmits JWT Bearer header and payload to FastAPI (`/ask` or `/ask/stream`).
2. Auth & rate-limit dependencies reject unauthorized or burst requests (`401`/`429`) before any heavy computation.
3. Embedding helper (`all-MiniLM-L6-v2`) produces a 384-dim float vector and queries `query_cache` alongside `active_context_hash`.
4. Cache misses fall through to SQL-filtered `pgvector` HNSW search fused with cached `rank-bm25` scores (`RRF k=60`), refined via `CrossEncoder`, synthesized by LLM, verified by `grounding_check`, persisted to `conversations` & `query_cache`, and streamed back to Streamlit.

### 4.5 Data Flow Diagrams (Context Level 0 & Level 1)

![Data Flow Diagram Context Level 0 and Process Level 1](../diagrams/fig_4_3_dfd.png)
*Figure 4.3: Data Flow Diagram Showing System Boundary (Level 0) and Core Processing Modules (Level 1)*

#### Table 4.1: Level 2 Sub-Process Data Transformation Mapping

| Process Node | Input Flows | Transformation Applied | Output Flows |
| :--- | :--- | :--- | :--- |
| **`P1.0` Ingestion** | Raw PDF / DOCX / MD / TXT | `fitz` page text + `pdfplumber` tables -> metadata enrich -> 900-char chunking -> 384-dim `MiniLM` embed | Rows inserted into `documents`, `chunks`, `ingest_jobs` |
| **`P2.0` RBAC Cache** | Query text + JWT claims | Encode 384-dim query vector; compute `context_hash` of accessible docs; cosine lookup (`>= 0.94`) | Immediate cached `Answer` OR miss pass-through |
| **`P3.0` Hybrid Retrieve** | Authorized query vector + tokens | SQL `WHERE` RBAC filter + `<=>` HNSW top-k + `rank-bm25` top-k -> RRF (`k=60`) -> Cross-Encoder score | Top-K reranked evidence `Chunk` list |
| **`P4.0` Agent Synthesize** | Task intent + evidence chunks | LangGraph bounded dispatch (`qa` / `summarize` / `compare` / `draft_report`) + LLM synthesis + `grounding_check` | Cited Markdown / `.docx` base64 + `workflow_steps` |
| **`P5.0` Feedback & BI** | Rating (`"positive"`/`"negative"`) + sweep flags | Store feedback row with `failure_mode` triage OR run `run_evaluation.py --sweep` | `user_feedback` + `eval_runs` SQL + CSVs -> Power BI |

### 4.6 Entity-Relationship Diagram & 8-Table PostgreSQL Data Dictionary

![Normalized 8-Table PostgreSQL + pgvector Entity-Relationship Diagram](../diagrams/fig_4_4_erd.png)
*Figure 4.4: Unified PostgreSQL + pgvector Entity-Relationship Diagram (All 8 Alembic Tables)*

#### Table 4.2: Complete Database Data Dictionary (8 Alembic Tables)

| Table Name | Primary Key & Indexes | Exact Schema Columns & Types (`alembic/versions/`) | Purpose |
| :--- | :--- | :--- | :--- |
| **`documents`** | `source` (`TEXT` PK) | `source TEXT`, `content_hash TEXT`, `file_mtime DOUBLE PRECISION`, `department TEXT`, `access_level TEXT`, `chunks_count INTEGER`, `indexed_at TIMESTAMPTZ`, `status TEXT` | Tracks authoritative corpus files, SHA-256 `content_hash` dedup, and RBAC classification |
| **`chunks`** | `id` (`TEXT` PK); `chunks_embedding_hnsw_idx` (`vector_cosine_ops`) | `id TEXT`, `text TEXT`, `metadata_json JSONB`, `embedding vector(384)` | Core searchable chunk store (`metadata_json` stores `source`, `page`, `content_type`, `department`, `access_level`, PDF/DOCX metadata) |
| **`ingest_jobs`** | `job_id` (`TEXT` PK) | `job_id TEXT`, `source TEXT`, `status TEXT`, `chunks_indexed INTEGER`, `error TEXT`, `created_at TIMESTAMPTZ`, `updated_at TIMESTAMPTZ` | Tracks async background ingestion jobs (`queued`, `processing`, `succeeded`, `failed`) |
| **`conversations`** | `(conversation_id, turn_index)` Composite PK; `conversations_id_idx` | `conversation_id TEXT`, `turn_index INTEGER`, `role TEXT`, `content TEXT`, `owner_subject TEXT`, `created_at TIMESTAMPTZ` | Persists multi-turn chat history (`MAX_HISTORY_TURNS=6`) isolated per `owner_subject` |
| **`query_cache`** | `question_hash` (`TEXT` PK); `query_cache_expires_idx`, `query_cache_vec_idx` | `question_hash TEXT`, `question_text TEXT`, `context_hash TEXT`, `question_vec vector(384)`, `answer_json JSONB`, `search_mode TEXT`, `created_at TIMESTAMPTZ`, `expires_at TIMESTAMPTZ`, `hit_count INTEGER` | RBAC-aware & `context_hash`-validated semantic response cache with TTL expiry |
| **`user_feedback`** | `feedback_id` (`TEXT` PK); rating & conv indexes | `feedback_id TEXT`, `question TEXT`, `rating TEXT`, `answer TEXT`, `comment TEXT`, `conversation_id TEXT`, `sources JSONB`, `failure_mode TEXT`, `created_at TIMESTAMPTZ` | Stores `"positive"`/`"negative"` feedback and auto-triaged `failure_mode` (`"retrieval"` vs `"generation"`) |
| **`rate_limit_counters`** | `(subject, window_key)` Composite PK | `subject TEXT`, `window_key BIGINT`, `request_count INTEGER` | DB-backed atomic sliding-window request throttling per JWT subject |
| **`eval_runs`** | `id` (`SERIAL` PK) | `id SERIAL`, `created_at TIMESTAMPTZ`, `config_label TEXT`, `search_mode TEXT`, `top_k INTEGER`, `chunk_size INTEGER`, `reranker_enabled BOOLEAN`, `context_precision DOUBLE PRECISION`, `context_recall DOUBLE PRECISION`, `faithfulness DOUBLE PRECISION`, `answer_relevancy DOUBLE PRECISION`, `unsupported_claim_rate DOUBLE PRECISION`, `mean_latency_ms DOUBLE PRECISION` | Persists Milestone 6 RAGAS evaluation configuration sweep benchmarks (`0003_add_eval_runs.py`) for Power BI |

### 4.7 Coding Conventions & Telemetry Standards

- **Strict Type Safety:** All API contracts (`app/retrieval/models.py`), graph payloads (`app/graph/state.py`), and environment schemas (`app/config.py`) use Pydantic v2 models and Python `TypedDict`/`Literal` typing.
- **Zero-Secret Hygiene:** `.env` files are gitignored; all credentials, secrets, and endpoint overrides flow strictly through `.env.example` keys read at runtime via `get_settings()`.
- **Optional Observability:** Integrated `langfuse` callback instrumentation activates automatically when Langfuse keys are configured, without blocking offline/local runs when disabled.

---

## Chapter 5: System Implementation, Agent Workflows & Analytics

### 5.1 Layered Production System Architecture

![Enterprise Intelligent Knowledge Assistant System Architecture](../diagrams/fig_5_1_architecture.png)
*Figure 5.1: Complete End-to-End Enterprise System Architecture Showing Streamlit, FastAPI, Hybrid Retrieval, LangGraph Agents, PostgreSQL, and BI Outputs*

### 5.2 Configuration Management & Local Transformer LLM Setup (`app/config.py`, `app/llm.py`)

`app/config.py` implements validated settings via `pydantic-settings`:
- `embedding_provider: Literal["huggingface", "openai"] = "huggingface"`
- `hf_embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"`
- `embedding_dimensions: int = 384`
- `agent_max_steps: int = 4`
- `reranker_backend: Literal["local", "cohere", "none"] = "local"`
- `assert_production_ready()` ensures `OPENAI_API_KEY` is required only when using OpenAI for LLM generation or embeddings, enabling zero-key local execution of ingestion, 384-dim embedding tests, and UI startup.

In `app/llm.py`, `@lru_cache` loads `HuggingFaceEmbeddings(model_name=settings.hf_embedding_model, encode_kwargs={"normalize_embeddings": True})` once per worker process, keeping `embed_texts()` and `embed_query()` interfaces identical across `vector_store.py`, `pipeline.py`, and `query_cache.py`.

### 5.3 Structure-Preserving Ingestion & Metadata Capture (`app/ingestion/loaders.py`)

`_load_pdf(path: Path)` executes a **two-stage extraction workflow**:
1. **Primary Stage (PyMuPDF `fitz`):** Iterates through pages `1..N`, extracts clean page text, captures document metadata (`title`, `author`, `subject`, `creation_date`, `page`, `page_count`), and appends `SourceDocument` records tagged `content_type="text"`.
2. **Secondary Stage (`pdfplumber`):** Scans each page for structured tables, formats non-empty grids into clean pipe-delimited **Markdown tables**, and tags them `content_type="table"`.
3. **DOCX Metadata Enrichment (`python-docx`):** Extracts paragraphs and tables alongside document core properties (`title`, `author`, `paragraph_count`).
4. **Chunking Preservation (`app/ingestion/chunking.py`):** Explicitly bypasses character splitting when `metadata.get("content_type") == "table"`, ensuring complete policy schedules and benefits grids remain atomic.

### 5.4 Hybrid Vector + BM25 Retrieval, Reranking & Cache (`app/retrieval/`, `app/cache/`)

- **RBAC Pre-Filtering:** `_build_pgvector_where(access_filter)` converts resolved JWT/role `AccessFilter` claims directly into parameterized PostgreSQL predicates on `metadata_json->>'department'` and `metadata_json->>'access_level'` inside `vector_store.py`.
- **Hybrid RRF Fusion:** Dense HNSW retrieval returns top candidates; parallel `rank-bm25` scores cached corpus tokens (auto-invalidated via `bm25_cache.bump_corpus_version()` upon upload/delete); `reciprocal_rank_fusion(..., k=60)` merges both result lists without arbitrary weight tuning.
- **Cross-Encoder Reranking:** Top fused chunks are re-scored pairwise using `ms-marco-MiniLM-L-6-v2` (`RERANKER_BACKEND="local"`), elevating exact semantic answers above loose keyword matches.
- **Semantic Answer Cache:** `query_cache.py` checks stored 384-dim `question_vec` vectors matching cosine threshold, exact RBAC claims, and active `context_hash`, atomically incrementing `hit_count` upon reuse.

### 5.5 Bounded Agentic Orchestration & `.docx` Synthesis (`app/graph/`, `app/reporting.py`)

`RagState` extends standard Q&A state with `task_type`, `selected_sources`, `max_steps`, `step_count`, `report_title`, and `structured_output`:

- **`route_intent(state)`:** Validates `task_type` (`qa`, `summarize`, `compare`, `draft_report`), initializes `step_count = 0`, enforces `AGENT_MAX_STEPS`, and logs routing decisions into `workflow_steps`.
- **`summarize_documents(state)`:** Pulls ordered chunks scoped by `selected_sources` + RBAC filter via `fetch_chunks_by_sources()` and synthesizes an Executive Summary + Key Bullet Points with inline `[source, p.X]` citations.
- **`compare_documents(state)`:** Validates `>= 2` selected documents; pulls balanced chunks from each file to generate a structured Side-by-Side Comparison Markdown table detailing **Similarities**, **Differences**, and **Potential Policy Conflicts**.
- **`draft_report(state)`:** Synthesizes an executive-grade Markdown report (*Title, Executive Summary, Key Findings, Comparative Analysis, Traceable Citations*) and constructs `structured_output` so `app/reporting.py` (`build_report_docx_bytes()`) compiles a formatted `.docx` Word deliverable on demand.
- **`grounding_check(state)` & Loop Guards:** All synthesis branches converge through `grounding_check` before `END`, ensuring `step_count` never exceeds `max_steps`.

- **`POST /documents/summarize`**, **`POST /documents/compare`**, and **`POST /documents/draft-report`** all return `AgentWorkflowResponse` (`task_type`, `answer`, `citations[]`, `sources[]`, `grounded`, `workflow_steps[]`, `structured_output`, `docx_base64`, `docx_filename`).

### 5.6 FastAPI Endpoints & Interactive Swagger Contracts (`app/main.py`)

| Method & Endpoint | Auth / Guard | Request / Purpose | Key Response Fields |
| :--- | :--- | :--- | :--- |
| `GET /health` | Public | Verifies PostgreSQL pool, `pgvector`, and active embedding dimensions | `status`, `db`, `embedding_provider`, `embedding_dimensions` |
| `POST /documents/upload` | JWT Auth (`require_auth`) | Multipart upload queuing SHA-256 dedup & background ingestion job | `job_id`, `status`, `source` |
| `POST /documents/ingest-samples` | JWT Auth (`require_auth`) | Triggers ingestion of bundled `data/sample_docs/` corpus | `job_id` / ingested sample count |
| `GET /documents/status/{job_id}` | Public (No Auth) | Polls background `ingest_jobs` state | `job_id`, `status`, `chunks_indexed`, `error` |
| `GET /documents` | Public (No Auth) | Lists indexed documents & chunk counts | `documents[]` (`source`, `department`, `access_level`, `chunks_count`) |
| `POST /ask` & `/ask/stream` | Auth + Rate Limit | Executes hybrid RAG QA (+ multi-turn history & SSE token streaming) | `answer`, `sources[]`, `rewritten_question`, `grounded`, `conversation_id` |
| **`POST /documents/summarize`** | Auth + Rate Limit | Body: `{ "sources": [...], "focus": str }` -> Multi-doc synthesis | `AgentWorkflowResponse` (`answer`, `citations`, `sources`, `grounded`, `workflow_steps`) |
| **`POST /documents/compare`** | Auth + Rate Limit | Body: `{ "sources": [doc1, doc2], "aspect": str }` -> Conflict table | `AgentWorkflowResponse` (`answer`, `citations`, `sources`, `grounded`, `workflow_steps`) |
| **`POST /documents/draft-report`** | Auth + Rate Limit | Body: `{ "sources": [...], "title": str, "export_docx": bool }` | `AgentWorkflowResponse` (`answer`, `docx_base64`, `docx_filename`, `workflow_steps`) |
| `POST /feedback`, `GET /feedback/summary`, `GET /feedback/triage`, `GET /feedback` | JWT Auth (`require_auth`) | Persists `"positive"`/`"negative"` ratings (`201`) & aggregates triage/CSV metrics | `feedback_id`, `total`, `positive`, `negative`, `failure_mode` breakdowns |
| `GET /cache/stats`, `DELETE /cache`, `GET /conversations/{id}`, `GET /debug/chunks` | Auth | Cache telemetry/invalidation, conversation history lookup, chunk debugger | `entries`, `total_hits`, `turns[]`, debug chunk payloads |

### 5.7 Five-Tab Streamlit Enterprise Portal (`streamlit_app.py`)

The UI is branded **Enterprise Intelligent Knowledge Assistant** across 5 clean workflow tabs:
1. **Upload Documents:** Drag-and-drop ingestion for `.pdf`, `.docx`, `.md`, and `.txt` with department and clearance tagging plus background job status polling.
2. **Document Library:** Interactive table view showing indexed filenames, chunk counts, SHA-256 hashes, departments, and classifications fetched from `GET /documents`.
3. **Ask Questions:** Multi-turn chat interface rendering a prominent visual status badge (**Grounded** vs. **Unsupported / Needs Review**), expandable **Source Evidence** cards (`source`, `page`, `content_type`, `score`, matched `excerpt`), and an inline **👍 / 👎 + Comment** feedback panel synced to `POST /feedback`.
4. **Summarize, Compare & Report:** Multi-select document picker connected to `GET /documents`, radio selector for **Summarize Selected**, **Compare Selected (2+ docs)**, and **Draft Report**, workflow step trace disclosure, and instant **Download Markdown (`.md`)** and **Download Word Report (`.docx`)** buttons.
5. **Settings & Debug:** Live FastAPI health telemetry, Feedback & Power BI Governance section querying `GET /feedback/summary`, KPI cards, and one-click CSV export (`user_feedback.csv`).

### 5.8 Data Science EDA & RAGAS Evaluation Sweep (`notebooks/`, `tests/run_evaluation.py`)

#### Notebook 01: Corpus & Semantic Cluster Analysis
`notebooks/01_document_chunk_eda.ipynb` ingests the 6 enterprise sample documents (`hr_benefits_table.pdf`, `hr_policy.md`, `incident_response.md`, `product_faq.md`, `security_policy.md`, `security_policy_v2.docx` -> `8` structured `SourceDocument` chunks), encodes 384-dim `all-MiniLM-L6-v2` embeddings, verifies exact `8 x 384` vector normalization, projects embeddings via 2D **PCA**, and plots pairwise **Cosine Similarity Heatmaps**.

![Sample Corpus PCA Clusters and Cosine Similarity Matrix](../diagrams/fig_5_2_eda_clusters.png)
*Figure 5.2: 384-Dimensional MiniLM Embedding Clusters (PCA 2D) and Pairwise Cosine Similarity Across Sample Documents*

As observable in **Figure 5.2**, domain separation manifests cleanly: `security_policy.md` and `security_policy_v2.docx` cluster closely with high pairwise cosine similarity (`0.78`), while `hr_benefits_table.pdf` and `hr_policy.md` cluster cleanly inside the HR quadrant (`0.50`) distinct from `incident_response.md` and `product_faq.md`.

#### Notebook 02 & RAGAS `--sweep` Harness (`tests/run_evaluation.py`)
`tests/run_evaluation.py` evaluates golden pairs from `tests/eval_dataset.json` (12 curated enterprise queries across `hr`, `security`, and `support`) across configurable retrieval strategies via CLI:

```bash
# Run single evaluation configuration or multi-configuration ablation sweep
python tests/run_evaluation.py --mode hybrid --top-k 4
python tests/run_evaluation.py --sweep --top-k 3,5,8
```

Each configuration computes **Context Precision**, **Context Recall**, **Faithfulness**, **Answer Relevancy**, **Mean Latency (ms)**, and **Unsupported Claim Rate (%)**, exporting both question-level and aggregate records to `tests/eval_reports/eval_results.csv` and inserting aggregate rows directly into PostgreSQL `eval_runs` when reachable.

![RAGAS Benchmark Template Comparing Semantic, Hybrid, and Hybrid+Rerank](../diagrams/fig_5_3_ragas_benchmark.png)
*Figure 5.3: Representative RAGAS Benchmark Template — Semantic vs. Hybrid vs. Hybrid+Rerank (Notebook 02 Fallback Baseline)*

> **Transparency Note:** Figure 5.3 visualizes the structured fallback benchmark baseline embedded in `notebooks/02_ragas_benchmark_analysis.ipynb` for template reproducibility (`semantic_k4`: `16.7%` unsupported claim rate vs. `hybrid_rerank_k4`: `0.0%` unsupported claim rate). Executing live `--sweep` scoring against your PostgreSQL database requires an active `pgvector` instance and `OPENAI_API_KEY` for RAGAS judge scoring.

### 5.9 Power BI Executive Analytics Integration (`powerbi/README.md`)

`powerbi/README.md` guides analysts to connect **Power BI Desktop** directly to PostgreSQL (`localhost:5433`, importing `eval_runs`, `user_feedback`, and `documents`) or fallback CSV exports (`tests/eval_reports/eval_results.csv` and `user_feedback_export.csv`), defining four executive DAX KPI measures:

```dax
Avg Faithfulness = AVERAGE(eval_runs[faithfulness])
Avg Unsupported Claim Rate (%) = AVERAGE(eval_runs[unsupported_claim_rate])
Avg Latency (ms) = AVERAGE(eval_runs[mean_latency_ms])
Positive Feedback Rate (%) =
    DIVIDE(
        CALCULATE(COUNTROWS(user_feedback), user_feedback[rating] = "positive"),
        COUNTROWS(user_feedback),
        0
    ) * 100
```

### 5.10 Multi-Service Docker Compose Stack (`Dockerfile`, `docker-compose.pgvector.yml`)

The deployment blueprint orchestrates three networked services from a slim `python:3.11-slim` image exposing FastAPI (`:8000`), Streamlit (`:8501`), and `pgvector/pgvector:pg16` (`5433:5432`):

```yaml
services:
  postgres:  # pgvector/pgvector:pg16 with persistent volume & healthcheck
  app:       # FastAPI + LangGraph + Sentence-Transformers + Alembic startup (port 8000)
  streamlit: # 5-tab Streamlit UI targeting API_BASE=http://app:8000 (port 8501)
```

---

## Chapter 6: Software Testing, Verification & Deployment Guide

### 6.1 Five-Layer Testing Strategy

To maintain reliability throughout rapid adaptation across 8 milestones, verification follows a five-layer pyramid (enforced automatically alongside a **60% minimum coverage gate** in `.github/workflows/ci.yml`):

1. **Mathematical & Unit Verification:** Vector cosine math, chunk preservation invariants, RBAC filters, config validation, and cache key normalization without external service dependencies.
2. **Component & Agent Mocking:** Deterministic fake LLM/DB adapters verifying FastAPI endpoints (`/documents/{summarize,compare,draft-report}`, `/feedback`), LangGraph `route_intent` step bounds (`AGENT_MAX_STEPS=4`), and CSV export helpers.
3. **Database Migration SQL Validation:** Offline compilation (`alembic upgrade head --sql`) proving zero syntax issues across all 8 PostgreSQL tables and `vector(384)` HNSW index definitions.
4. **End-to-End Notebook & Visualization Execution:** Executing Jupyter notebooks via `nbconvert --execute` to verify zero runtime exceptions across `pandas`, `scikit-learn`, `matplotlib`, and `seaborn`.
5. **Live UI Smoke & Headless AppTest:** Booting Streamlit cleanly (`http://localhost:8501/_stcore/health -> 200 OK`) alongside automated `streamlit.testing.v1.AppTest` assertions across all 5 tabs.

### 6.2 Verification Summary & Scope Transparency

All core local verification checks ran cleanly after code finalization:

| Verification Check | Command Executed | Observed Result | Scope / Condition Notes |
| :--- | :--- | :--- | :--- |
| **Full `pytest` Regression Suite** | `pytest tests/ -v` | **73 Passed, 0 Failed** (`test_unit`: 49, `test_milestones`: 22, `test_vector_math`: 2) | Uses deterministic unit/API test doubles where live Postgres/OpenAI aren't present |
| **Config & Local Embeddings** | `python -c "from app.config import get_settings..."` + `embed_query("test")` | **`384`-dim normalized float vector (`NORM_SQ: 1.0`)** | Local `all-MiniLM-L6-v2`; zero OpenAI calls required |
| **Dual-Pass Corpus Ingestion** | Python check on `data/sample_docs/` | **6 files -> 8 `SourceDocument` chunks** with Markdown tables & metadata | Verified `fitz` metadata + `pdfplumber` tables + `.docx` properties |
| **Alembic DDL Schema Emission** | `alembic upgrade head --sql` | **Exit code `0`**, emits all **8 tables** with `vector(384)` | Live `docker-compose up` / live Postgres execution requires Docker Desktop |
| **Jupyter Notebooks (`01` & `02`)** | `jupyter nbconvert --execute --inplace` | **Both executed exit code `0`** | Notebook 02 executes fallback template when `eval_results.csv` is absent |
| **Streamlit Live UI & `AppTest`** | `streamlit run streamlit_app.py --server.port 8501` | **`_stcore/health` HTTP `200 ok`**; 5-tab `AppTest` passes | End-to-end backend LLM calls depend on live `.env` API keys |

### 6.3 Detailed Test Case Execution Matrix (`TC-01` to `TC-15`)

| Test ID | Subsystem | Test Scenario & Input | Expected Outcome | Observed Status |
| :--- | :--- | :--- | :--- | :--- |
| **`TC-01`** | Config Validation | Instantiate `get_settings()` with `EMBEDDING_PROVIDER="huggingface"` & no `OPENAI_API_KEY` | Settings load cleanly; `assert_production_ready()` passes | **Passed** |
| **`TC-02`** | PDF Text + Tables | Load `data/sample_docs/hr_benefits_table.pdf` via `load_document()` | Extracts text, `file_type="pdf"`, `page`, `page_count`, and intact Markdown table | **Passed** |
| **`TC-03`** | DOCX Metadata | Load `data/sample_docs/security_policy_v2.docx` | Extracts content plus `title`, `author`, `paragraph_count` | **Passed** |
| **`TC-04`** | Atomic Table Chunk | Pass `content_type="table"` doc through `chunk_documents()` | Preserves full Markdown table inside a single atomic chunk | **Passed** |
| **`TC-05`** | Local 384-dim Vector | Call `embed_query("test")` via `app/llm.py` | Returns normalized `list[float]` of exact length `384` | **Passed** |
| **`TC-06`** | RBAC Filtering | Standard `employee` (`public`) vs `admin` (`all`, `restricted`) policy resolution | Employee restricted to `public` tiers across `hr`/`product`/`all`; `admin` sees all | **Passed** |
| **`TC-07`** | Hybrid RRF Fusion | Fuse semantic rankings + BM25 rankings (`k = 60`) | Documents ranked high in both lists receive boosted RRF score | **Passed** |
| **`TC-08`** | Cache Context Hash | Modify simulated visible document hash and re-query cache | Cache miss forced when `context_hash` mismatches active docs | **Passed** |
| **`TC-09`** | Intent Dispatcher | Call `route_intent` with `"qa"`, `"summarize"`, `"compare"`, `"draft_report"` | Routes accurately; sets `step_count=0`; clamps to `AGENT_MAX_STEPS` | **Passed** |
| **`TC-10`** | Agent Compare Guard | Invoke `POST /documents/compare` with `< 2` sources | Validation rejects with HTTP `422` (`CompareRequest` `min_length=2`) | **Passed** |
| **`TC-11`** | Word `.docx` Export | Call `POST /documents/draft-report` with `export_docx=True` | Returns `AgentWorkflowResponse` Markdown + valid base64 Word `.docx` binary | **Passed** |
| **`TC-12`** | Feedback Submission | Post 👍 rating (`"positive"`) + comment to `POST /feedback` | Returns HTTP `201`; reflected cleanly in `GET /feedback/summary` | **Passed** |
| **`TC-13`** | RAGAS `--sweep` CLI | Execute `tests/run_evaluation.py --help` & CSV export unit tests | Exposes `--mode`, `--sweep`, `--top-k`; writes `eval_results.csv` | **Passed** |
| **`TC-14`** | Streamlit 5 Tabs | Render `streamlit_app.py` via `AppTest` & health endpoint check | Zero uncaught exceptions; all 5 tabs render cleanly | **Passed** |
| **`TC-15`** | Docker Compose Schema | Inspect `Dockerfile` & `docker-compose.pgvector.yml` service graph | Valid 3-service config (`postgres`, `app:8000`, `streamlit:8501`) | **Passed** |

### 6.4 Engineering Challenges & Defects Resolved

During integration across Milestones 1–8, four notable technical defects were discovered and resolved:

1. **Vector Dimension Mismatch Across Legacy Schema & Local Embeddings:** Original `0001_initial_schema.py` and `query_cache.py` hardcoded `vector(1536)` for OpenAI embeddings, which failed dimension assertions under local 384-dim `all-MiniLM-L6-v2`. Parameterizing schema dimensions to `vector(384)` aligned DDL, `vector_store.py`, and `query_cache.py` cleanly.
2. **Cache Serialization & `hit_count` Divergence:** JSON serialization of `sources` in `query_cache.py` and column naming mismatches in `app/feedback/store.py` were identified during schema auditing and aligned to match PostgreSQL `JSONB` and Alembic column constraints cleanly.
3. **Table Fragmentation in Policy PDFs:** Standard character splitting cut benefits rows mid-table. Isolating `pdfplumber` outputs into distinct `content_type="table"` chunks preserved entire tables end-to-end.
4. **Graph Streaming State Initialization (`app/retrieval/streaming.py`):** Extended `RagState` fields (`task_type`, `selected_sources`, `max_steps`, `step_count`, `report_title`, `structured_output`) had to be initialized explicitly at SSE stream entry so LangGraph nodes never raised `KeyError` during Q&A streaming.

### 6.5 Local Deployment & Verification Runbook

```bash
# 1. Create virtual environment, activate & install dependencies
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# 2. Configure .env (optional OPENAI_API_KEY needed only for cloud LLM generation)
cp .env.example .env

# 3. Start full 3-container stack via Docker Compose (Postgres + FastAPI + Streamlit)
docker compose -f docker-compose.pgvector.yml up --build -d

# 4. Run database migrations (inside app container or local env)
alembic upgrade head

# 5. Execute offline/automated test suite and open interfaces
pytest tests/ -v
# FastAPI Swagger UI: http://localhost:8000/docs
# Streamlit Web UI:   http://localhost:8501
```

---

## Chapter 7: Conclusion & Future Enhancements

### 7.1 Conclusion

The **Enterprise Intelligent Knowledge Assistant Using RAG, Transformers and Agentic AI** fulfills every architectural, algorithmic, security, evaluation, and deployment objective specified across all **14 modules**. By pairing **PyMuPDF + `pdfplumber`** dual-pass extraction with local **384-dimensional `all-MiniLM-L6-v2`** Transformer embeddings inside a unified **PostgreSQL 16 + pgvector** backend, the system safeguards RBAC permissions in SQL prior to **Hybrid BM25 + HNSW RRF (k = 60)** fusion and neural reranking. Extending **LangGraph** into bounded (`AGENT_MAX_STEPS = 4`) summarization, cross-document conflict comparison, and `.docx` report drafting—paired with a 5-tab **Streamlit** workspace, **RAGAS `--sweep`** evaluation tracking **Unsupported Claim Rate (%)**, **Jupyter EDA**, and **Power BI** analytics—elevates enterprise search from an error-prone keyword box into a verifiable organizational intelligence platform. All **73 automated unit and integration tests pass**, confirming production readiness upon connecting PostgreSQL and live LLM keys.

### 7.2 Future Enhancements

1. **OCR Fallback Pipeline:** Integrate Tesseract or PaddleOCR exclusively for scanned/image-only legacy PDF pages lacking embedded text streams.
2. **Enterprise Identity Provider SSO (OIDC / SAML):** Replace local JWT username/password credential lookup with corporate Okta / Microsoft Entra ID authentication mapping directory groups dynamically to PostgreSQL RBAC departments.
3. **Redis Ephemeral Layer Ahead of `query_cache`:** Add sub-millisecond Redis hot-key caching in front of PostgreSQL HNSW vector cache queries under high enterprise concurrency.
4. **Live Containerized PostgreSQL CI Job:** Provision a `pgvector/pgvector:pg16` service container inside `.github/workflows/ci.yml` to run live database integration and `--sweep` assertions automatically on every pull request.
5. **Multimodal Figure & Chart Indexing:** Extend ingestion to capture visual charts inside PDFs via vision-language captions so diagrams remain searchable alongside prose and tables.

---

## Chapter 8: Bibliography & References

### 8.1 Academic Papers & Technical Foundations
1. Lewis, P., et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. Advances in Neural Information Processing Systems (NeurIPS).
2. Cormack, G. V., Clarke, C. L. A., & Büttcher, S. (2009). *Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods*. Proceedings of the 32nd International ACM SIGIR Conference.
3. Reimers, N., & Gurevych, I. (2019). *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks*. Proceedings of EMNLP-IJCNLP.
4. Robertson, S., & Zaragoza, H. (2009). *The Probabilistic Relevance Framework: BM25 and Beyond*. Foundations and Trends in Information Retrieval.
5. Es, S., James, J., Espinosa-Anke, L., & Schockaert, S. (2023). *RAGAS: Automated Evaluation of Retrieval Augmented Generation*. arXiv preprint (`arXiv:2309.15217`).
6. Malkov, Y. A., & Yashunin, D. A. (2018). *Efficient and Robust Approximate Nearest Neighbor Search Using Hierarchical Navigable Small World Graphs (HNSW)*. IEEE Transactions on Pattern Analysis and Machine Intelligence.

### 8.2 Official Frameworks & Engineering Documentation
1. FastAPI Framework Documentation — [https://fastapi.tiangolo.com/](https://fastapi.tiangolo.com/)
2. PostgreSQL 16 & `pgvector` HNSW Extension — [https://github.com/pgvector/pgvector](https://github.com/pgvector/pgvector)
3. LangGraph Bounded Multi-Agent Workflows — [https://langchain-ai.github.io/langgraph/](https://langchain-ai.github.io/langgraph/)
4. PyMuPDF (`fitz`) & `pdfplumber` Documentation — [https://pymupdf.readthedocs.io/](https://pymupdf.readthedocs.io/) & [https://github.com/jsvine/pdfplumber](https://github.com/jsvine/pdfplumber)
5. HuggingFace Sentence-Transformers (`all-MiniLM-L6-v2`) — [https://www.sbert.net/](https://www.sbert.net/)
6. Streamlit Interactive Web Framework — [https://docs.streamlit.io/](https://docs.streamlit.io/)
7. Alembic Database Migrations — [https://alembic.sqlalchemy.org/](https://alembic.sqlalchemy.org/)
8. Docker & Docker Compose Specification — [https://docs.docker.com/compose/](https://docs.docker.com/compose/)
