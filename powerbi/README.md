# Power BI Analytics & Monitoring Dashboard Setup

This guide explains how to connect **Power BI Desktop** to the **Enterprise Intelligent Knowledge Assistant** PostgreSQL database or CSV exports to monitor RAGAS evaluation quality, retrieval vs. generation failures, user feedback, and indexed document coverage.

---

## Option A — Direct Connection to PostgreSQL (`localhost:5433`)

### 1. Prerequisites
1. Ensure the PostgreSQL + pgvector container (or local instance) is running and migrations are applied:
   ```bash
   docker-compose -f docker-compose.pgvector.yml up -d postgres
   alembic upgrade head
   ```
2. Install the **Npgsql** PostgreSQL driver if prompted by Power BI Desktop (or use Power BI Desktop's built-in PostgreSQL connector).

### 2. Connect Power BI Desktop
1. Open **Power BI Desktop** → **Get Data** → **Database** → **PostgreSQL database**.
2. Enter connection details:
   - **Server:** `localhost:5433`
   - **Database:** `rag`
   - **Data Connectivity mode:** `Import` (recommended for fast report slicing) or `DirectQuery`.
3. Under **Database** authentication, enter:
   - **Username:** `rag` (or your `POSTGRES_USER`)
   - **Password:** `rag` (or your `POSTGRES_PASSWORD`)
4. In the **Navigator**, select the three core analytics tables:
   - `eval_runs` — RAGAS benchmark runs (`config_label`, `search_mode`, `top_k`, `chunk_size`, `reranker_enabled`, `context_precision`, `context_recall`, `faithfulness`, `answer_relevancy`, `unsupported_claim_rate`, `mean_latency_ms`, `created_at`)
   - `user_feedback` — User ratings and failure triage (`feedback_id`, `question`, `rating`, `failure_mode`, `comment`, `conversation_id`, `created_at`)
   - `documents` — Indexed document inventory (`source`, `department`, `access_level`, `chunks_count`, `indexed_at`, `status`)
5. Click **Load** (or **Transform Data** to parse timestamps and boolean flags).

---

## Option B — CSV Exports (`eval_results.csv` & `user_feedback.csv`)

If you are running offline or without direct database connectivity:

1. **RAGAS Evaluation Export:**
   Run the evaluation sweep script:
   ```bash
   python tests/run_evaluation.py --sweep --top-k 3,5,8
   ```
   In Power BI Desktop: **Get Data** → **Text/CSV** → select `tests/eval_reports/eval_results.csv`.
   - Filter `record_type = "aggregate"` for configuration-level comparisons.
   - Filter `record_type = "question"` for per-question drilldowns.

2. **User Feedback Export:**
   Open the Streamlit UI → **Settings & Debug** tab → **Feedback & Export Panel (Power BI)** → click **Fetch Feedback Logs for CSV** → **Download Feedback CSV (Power BI)** (`user_feedback.csv`).
   Load `user_feedback.csv` via **Get Data** → **Text/CSV**.

---

## Recommended Power BI Visuals & DAX Measures

### Suggested DAX Measures
```DAX
Avg Faithfulness = AVERAGE(eval_runs[faithfulness])
Avg Answer Relevancy = AVERAGE(eval_runs[answer_relevancy])
Avg Context Precision = AVERAGE(eval_runs[context_precision])
Avg Context Recall = AVERAGE(eval_runs[context_recall])
Avg Unsupported Claim Rate (%) = AVERAGE(eval_runs[unsupported_claim_rate])
Avg Latency (ms) = AVERAGE(eval_runs[mean_latency_ms])

Total Feedback = COUNTROWS(user_feedback)
Positive Feedback Rate (%) =
    DIVIDE(
        CALCULATE(COUNTROWS(user_feedback), user_feedback[rating] = "positive"),
        COUNTROWS(user_feedback),
        0
    ) * 100
```

### Dashboard Layout
1. **Top KPI Cards Row:**
   - `Avg Faithfulness` (target ≥ 0.85)
   - `Avg Answer Relevancy` (target ≥ 0.85)
   - `Avg Unsupported Claim Rate (%)` (lower is better)
   - `Avg Latency (ms)`
   - `Positive Feedback Rate (%)`
   - `SUM(documents[chunks_count])` (Total Indexed Chunks)
2. **Clustered Bar / Column Chart — Retrieval Strategy Comparison:**
   - **X-axis:** `eval_runs[config_label]` (or `search_mode` + `reranker_enabled`)
   - **Y-axis:** `Avg Faithfulness`, `Avg Answer Relevancy`, `Avg Context Precision`, `Avg Context Recall`
3. **Line & Clustered Column Chart — Latency vs. Top-K & Quality Tradeoff:**
   - **X-axis:** `eval_runs[top_k]`
   - **Column Y-axis:** `Avg Faithfulness`
   - **Line Y-axis:** `Avg Latency (ms)`
   - **Legend / Slicer:** `eval_runs[search_mode]`, `eval_runs[reranker_enabled]`
4. **Donut Chart & Triage Table — User Feedback Failure Modes:**
   - **Legend:** `user_feedback[failure_mode]` (`retrieval` vs `generation`)
   - **Table:** `question`, `rating`, `failure_mode`, `comment`, `created_at`
5. **Document Coverage Bar Chart:**
   - **Axis:** `documents[department]`
   - **Legend:** `documents[access_level]`
   - **Values:** `SUM(documents[chunks_count])`
