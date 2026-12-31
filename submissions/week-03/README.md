# Week 03 — Compare Chunk Sizes & Overlap Using Labeled Evidence Passages

- **Assigned:** `28 Dec 2026` | **Submitted:** `31 Dec 2026`
- **Git Tag:** `week-03`
- **Task:** Create alternative chunking configurations, annotate relevant passages for sample questions, and compare retrieval recall and context fragmentation.

## Deliverables

| Artifact | Link |
| :--- | :--- |
| **Final Week 03 Report (Word)** | [Week03_RAG_Project_Report_Yash_Chaudhari_Final.docx](../../docs/week-03/Week03_RAG_Project_Report_Yash_Chaudhari_Final.docx) |
| **Week 03 Submission Bundle (ZIP)** | [Week03_Enterprise_RAG_Submission_Final.zip](../../docs/week-03/Week03_Enterprise_RAG_Submission_Final.zip) |
| **Task Summary (Markdown)** | [Week_03_Task_Chunking_Comparison_and_Validation.md](../../docs/week-03/Week_03_Task_Chunking_Comparison_and_Validation.md) |

## Labeled Evidence & Experimental Data

- [week03_labeled_evidence.json](../../data/eval/week03_labeled_evidence.json) — `19` golden questions (`Q01`–`Q19`) annotated with `34` verbatim evidence passages verified against Week 02 extracted JSONL
- [week03_chunking_summary.csv](../../data/chunking/week03_chunking_summary.csv) — `24` aggregate rows (`8` configs × `3` retrievers: BM25, Dense `all-MiniLM-L6-v2`, Hybrid RRF `k=60`)
- [week03_chunking_per_question.csv](../../data/chunking/week03_chunking_per_question.csv) — `456` per-question metric rows
- [week03_chunking_report.json](../../data/chunking/week03_chunking_report.json) — structured report & geometry breakdown

## Key Visuals

### Recall@5 & Precision–Recall Tradeoff
![Recall vs Chunk Size](../../docs/diagrams/fig_w3_1_recall_vs_chunk_size.png)

### Context Fragmentation & Pareto Frontier
![Fragmentation Tradeoff](../../docs/diagrams/fig_w3_2_fragmentation_tradeoff.png)

### Category Recall Heatmap & 900-Char Ablation
![Category Heatmap and Ablation](../../docs/diagrams/fig_w3_3_category_heatmap_and_ablation.png)

## Key Result Summary (`Hybrid RRF, top_k=5`)

- **Production config `C5_900_o150` (`900 / 150`, intact tables):** **`91.2%`** R@5 (tied highest), **`89.5%`** R@3 (highest), **`0.0%`** evidence splits, **`65.3%`** Context Precision@5 (`+7.4 pp` vs `1800/0`), **`100.0%`** on Direct Factual, Table Extraction, and Version Conflict.
- **Overlap gain at `900` chars (`900/0 → 900/150`):** Splits drop `5.9% → 0.0%`, R@3 rises `+4.4 pp`, R@5 rises `+4.4 pp`, Version Conflict rises `87.5% → 100.0%` for only `+4%` storage overhead.

## Implementation & Tests

- [app/ingestion/chunking.py](../../app/ingestion/chunking.py) — backwards-compatible `chunk_size`, `chunk_overlap`, and `keep_tables_intact` overrides
- [scripts/benchmark_week03_chunking.py](../../scripts/benchmark_week03_chunking.py) — reproducible offline benchmark
- [tests/test_week03_chunking.py](../../tests/test_week03_chunking.py)

```powershell
.\.venv\Scripts\python.exe scripts\benchmark_week03_chunking.py
.\.venv\Scripts\python.exe -m pytest tests/test_week03_chunking.py -v
```
