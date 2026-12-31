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

- [week03_labeled_evidence.json](../../data/eval/week03_labeled_evidence.json) — `19` golden questions (`Q01`–`Q19`) annotated with `40` verbatim evidence passages (`v2.0`, `19` table) verified against Week 02 extracted JSONL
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

## Key Result Summary (`Hybrid RRF, top_k=5`, 2× Reviewed)

- **Production default `C5_900_o150` (`900 / 150`, intact tables, `GATE-08`):** **`90.9%`** R@5 (tied highest intact-header), **`89.8%`** R@3 (highest across all 8 configs), **`30.5%`** Evidence P@5 (`65.3%` Doc P@5), **`0.0%`** evidence splits, **`100.0%`** header-intact table evidence, **`0.682`** MRR (`77.59/100` composite), and **`100.0%`** on Direct Factual, Table Extraction, and Version Conflict.
- **Overlap gain at `900` chars (`900/0 → 900/150`):** `+5.8%` text-only storage (`1.058×`, `1.036×` whole corpus) cuts splits `7.5% → 0.0%`, cuts true mid-sentence breaks `29.4% → 20.6%`, lifts R@3 `+5.4 pp` (`84.4% → 89.8%`), R@5 `+5.4 pp` (`85.4% → 90.9%`), EvP@5 `+3.2 pp` (`27.4% → 30.5%`), and Version Conflict `87.5% → 100.0%`.
- **Table-split ablation (`C5` vs `C8`):** Splitting `DOC-008` creates **`2` headerless continuation chunks**, dropping header-intact table evidence **`100.0% → 79.0%` (`-21.0 pp`)**, MRR `0.682 → 0.671`, and composite `77.59 → 74.92`.
- **Whole-page ceiling transparency (`C7_1800_o0`):** Wins raw composite (`80.45/100`, MRR `0.735`) because **`15/17` Tier A text parts fit inside `1,800` chars**; `C5_900_o150` stays the production default to avoid 2× prompt token bloat on large Tier B PDFs and because it leads on R@3 and EvP@5.

## Implementation & Tests

- [app/ingestion/chunking.py](../../app/ingestion/chunking.py) — backwards-compatible `chunk_size`, `chunk_overlap`, and `keep_tables_intact` overrides
- [scripts/benchmark_week03_chunking.py](../../scripts/benchmark_week03_chunking.py) — reproducible offline benchmark
- [tests/test_week03_chunking.py](../../tests/test_week03_chunking.py)

```powershell
.\.venv\Scripts\python.exe scripts\benchmark_week03_chunking.py
.\.venv\Scripts\python.exe -m pytest tests/test_week03_chunking.py -v
```
