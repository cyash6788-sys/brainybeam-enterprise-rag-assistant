# Week 03 — Chunk Size, Overlap & Evidence Fragmentation Comparison

**Project:** Enterprise Intelligent Knowledge Assistant Using RAG, Transformers and Agentic AI  
**Student:** Yash Suresh Chaudhari (`2505102310003`) — M.Sc. Data Science (Sem 4), Parul University  
**Host Organization:** Brainybeam Info-Tech PVT LTD, Ahmedabad (External Guide: Mr. Sagar Jasani)  
**Assigned:** `28 Dec 2026` | **Submitted:** `31 Dec 2026`  
**Status:** `PASS` — 8 configs × 3 retrievers (`BM25`, `Dense all-MiniLM-L6-v2`, `Hybrid RRF k=60`), 19 questions, 34 verbatim labeled passages.

## 1. Hybrid RRF Summary Table (`top_k = 5`)

| Config (Size/Ov) | Chunks | Split Rate | Mid-Sent % | Redund. | R@3 | R@5 | TokCov@5 | MRR | P@5 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `C1_300_o0` (300 / 0) | 120 | 14.7% | 45.8% | 1.00× | **72.8%** | **78.1%** | 88.8% | 0.607 | 73.7% |
| `C2_300_o60` (300 / 60) | 120 | 17.6% | 50.0% | 1.02× | **70.2%** | **70.2%** | 86.1% | 0.553 | 71.6% |
| `C3_600_o100` (600 / 100) | 72 | 2.9% | 33.3% | 1.02× | **81.6%** | **86.8%** | 91.4% | 0.675 | 66.3% |
| `C4_900_o0` (900 / 0) | 58 | 5.9% | 38.2% | 1.00× | **85.1%** | **86.8%** | 92.4% | 0.680 | 64.2% |
| `C5_900_o150` (900 / 150 ★) | 58 | 0.0% | 29.4% | 1.04× | **89.5%** | **91.2%** | 92.8% | 0.694 | 65.3% |
| `C6_1200_o200` (1200 / 200) | 50 | 0.0% | 11.5% | 1.02× | **86.8%** | **89.5%** | 92.6% | 0.690 | 59.0% |
| `C7_1800_o0` (1800 / 0) | 43 | 0.0% | 0.0% | 1.00× | **86.8%** | **91.2%** | 93.0% | 0.729 | 57.9% |
| `C8_900_o150_split_tbl` (900 / 150 (split tbl)) | 60 | 0.0% | 29.4% | 1.04× | **89.5%** | **91.2%** | 94.0% | 0.680 | 68.4% |

## 2. Key Findings & Production Decision
- **Overlap isolation at 900 chars (`C4_900_o0` → `C5_900_o150`):** `150` chars overlap adds just `+4%` storage (`1.00× → 1.04×`), cuts labeled evidence splits from **`5.9% → 0.0%`**, boosts Hybrid **R@3 `85.1% → 89.5%`**, **R@5 `86.8% → 91.2%`**, and **Version Conflict R@5 `87.5% → 100.0%`**.
- **Aggressive fragmentation hurts (`300/0`, `300/60`):** `120` tiny chunks split `14.7%–17.6%` of evidence passages, cause `45.8%–50.0%` mid-sentence breaks, and drop Hybrid R@5 to `70.2%–78.1%`.
- **Production choice — retain `C5_900_o150` (`GATE-08`):** Ties highest R@5 (`91.2%`), leads R@3 (`89.5%`), achieves `0.0%` splits, and keeps **`+7.4 pp` higher Context Precision@5 (`65.3%`) than `1800/0` (`57.9%`)**. While `1800/0` achieves slightly higher MRR (`0.729`) on short synthetic pages, `900/150` scales cleanly to multi-hundred-page Tier B PDFs.
- **Table protection matters (`C5` vs `C8`):** Splitting tables breaks `DOC-008`'s `2,277`-char checklist into 3 pieces (`24 → 26` table chunks) and drops Hybrid MRR from **`0.694 → 0.680`**.

## 3. Reproducible Commands
```powershell
.\.venv\Scripts\python.exe scripts\benchmark_week03_chunking.py
.\.venv\Scripts\python.exe -m pytest tests/test_week03_chunking.py -v
```
