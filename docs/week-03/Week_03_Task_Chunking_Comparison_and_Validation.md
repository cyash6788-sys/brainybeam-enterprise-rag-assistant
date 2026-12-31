# Week 03 — Chunk Size, Overlap & Evidence Fragmentation Comparison (Dataset v2.0)

**Project:** Enterprise Intelligent Knowledge Assistant Using RAG, Transformers and Agentic AI  
**Student:** Yash Suresh Chaudhari (`2505102310003`) — M.Sc. Data Science (Sem 4), Parul University  
**Host Organization:** Brainybeam Info-Tech PVT LTD, Ahmedabad (External Guide: Mr. Sagar Jasani)  
**Assigned:** `28 Dec 2026` | **Submitted:** `31 Dec 2026` (`2×` Reviewed & Rectified)  
**Scope:** `8` configs × `3` retrievers (`BM25`, `Dense all-MiniLM-L6-v2`, `Hybrid RRF k=60`), `19` questions, `40` verbatim labeled passages (`19` table).

## 1. Hybrid RRF Summary Table (`top_k = 5`)

| Config (Size/Ov) | Chunks | Split % | HdrLoss / HdrEv% | MidCut % | OrphH | All/Txt Red. | R@3 | R@5 | MRR | EvP@5 | DocP@5 | Comp |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `C1_300_o0` (300 / 0) | 120 | 12.5% | 0 / 100.0% | 26.0% | 25 | 0.997× / 0.995× | **72.5%** | **77.8%** | 0.590 | **25.3%** | 73.7% | 70.36 |
| `C2_300_o60` (300 / 60) | 120 | 15.0% | 0 / 100.0% | 30.2% | 25 | 1.025× / 1.040× | **69.9%** | **69.9%** | 0.545 | **22.1%** | 71.6% | 64.45 |
| `C3_600_o100` (600 / 100) | 72 | 2.5% | 0 / 100.0% | 20.8% | 7 | 1.018× / 1.028× | **81.9%** | **87.2%** | 0.674 | **28.4%** | 66.3% | 75.90 |
| `C4_900_o0` (900 / 0) | 58 | 7.5% | 0 / 100.0% | 29.4% | 3 | 0.999× / 0.999× | **84.4%** | **85.4%** | 0.668 | **27.4%** | 64.2% | 76.61 |
| `C5_900_o150` (900 / 150 ★) | 58 | 0.0% | 0 / 100.0% | 20.6% | 3 | 1.036× / 1.058× | **89.8%** | **90.9%** | 0.682 | **30.5%** | 65.3% | 77.59 |
| `C6_1200_o200` (1200 / 200) | 50 | 0.0% | 0 / 100.0% | 3.9% | 2 | 1.020× / 1.031× | **87.2%** | **89.8%** | 0.703 | **28.4%** | 59.0% | 78.15 |
| `C7_1800_o0` (1800 / 0) | 43 | 0.0% | 0 / 100.0% | 0.0% | 0 | 1.000× / 1.000× | **87.2%** | **90.9%** | 0.735 | **28.4%** | 57.9% | 80.45 |
| `C8_900_o150_split_tbl` (900 / 150 (split tbl)) | 60 | 0.0% | 2 / 79.0% | 20.6% | 3 | 1.044× / 1.058× | **89.8%** | **92.2%** | 0.671 | **32.6%** | 68.4% | 74.92 |

*Composite Formula (0–100):* `0.25*R@5 + 0.20*R@3 + 0.15*EvP@5 + 0.15*(100*MRR) + 0.15*HeaderIntactEv% + 0.10*(100-SplitRate%) - 50*max(0, TextRedund-1)`

## 2. Key Findings & Transparent Decision
- **Overlap gain at 900 chars (`C4_900_o0` → `C5_900_o150`):** `+5.8%` text-only storage (`1.058×`, `1.036×` whole corpus) eliminates evidence splits (`7.5% → 0.0%`), cuts true mid-sentence breaks (`29.4% → 20.6%`), and lifts Hybrid **R@3 `84.4% → 89.8%`**, **R@5 `85.4% → 90.9%`**, **MRR `0.668 → 0.682`**, and **EvP@5 `27.4% → 30.5%`**.
- **Evidence P@5 exposes tiny-chunk dilution:** `C1_300_o0` looks highest on doc-level P@5 (`73.7%`), yet its true **Evidence-Level P@5 is only `25.3%`** (vs **`30.5%`** for `C5_900_o150`), with `12.5%` splits and `25` orphaned headings.
- **Table-split ablation exposes header loss (`C5` vs `C8`):** Splitting `DOC-008` creates **`2` headerless continuation chunks**, dropping **`header_intact_evidence_rate_pct` from `100.0% → 79.0%`** (`-21.0 pp`), lowering MRR (`0.682 → 0.671`) and composite score (`77.59 → 74.92`). Raw `R@5` rises slightly (`92.2%`) solely because two headerless `DOC-008` fragments rank separately in top-5.
- **Raw benchmark winner vs. production default (`GATE-08`):** `C7_1800_o0` wins raw composite (`80.45/100`, MRR `0.735`) because **`15/17` Tier A text parts fit inside `1,800` chars** (approximating whole-page retrieval). **`C5_900_o150` (`77.59/100`) is retained as the production default** because it leads all intact-header configs on **R@3 (`89.8%`)** and **EvP@5 (`30.5%`)**, ties `C7` on **R@5 (`90.9%`)**, maintains `0.0%` splits and `100.0%` intact table headers, and avoids 2× prompt token bloat on large Tier B enterprise PDFs.

## 3. Reproducible Commands
```powershell
.\.venv\Scripts\python.exe scripts\benchmark_week03_chunking.py
.\.venv\Scripts\python.exe -m pytest tests/test_week03_chunking.py -v
```
