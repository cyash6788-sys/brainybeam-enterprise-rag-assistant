# Week 02 — Format-Specific Extraction, Headings, Page Numbers & Metadata Validation

**Project:** Enterprise Intelligent Knowledge Assistant Using RAG, Transformers and Agentic AI  
**Student:** Yash Suresh Chaudhari (`2505102310003`) — M.Sc. Data Science (Sem 4), Parul University  
**Host Organization:** Brainybeam Info-Tech PVT LTD, Ahmedabad (External Guide: Sagar Jasani)  
**Assigned:** `21 Dec 2026` | **Submitted:** `23 Dec 2026`  
**Status:** `PASS` — 18 files, 49 parts, 69 Tier A headings, 12/12 spot-checks (100.0% mean retention), `93 / 93` pytest passing.

## 1. Summary of Enhancements (`app/ingestion/loaders.py`)
- **PDF (`.pdf`):** Heading-aware `PyMuPDF` (`fitz`) `get_text('dict')` extraction promoting title/section fonts into `#` / `##` and populating `headings[]`, paired with `pdfplumber` atomic Markdown tables (`content_type='table'`), `page`, `page_count`, `word_count`, and `char_count`.
- **Word (`.docx`):** XML-order traversal promoting `Title`, `Heading 1–4`, and bold `Normal >= 14pt` headings into `#`–`####`, capturing `headings[]`, `page=1`, `page_count=1`, `table_count`, and core properties.
- **Markdown (`.md`) & Plain Text (`.txt`):** YAML frontmatter / `KEY: VALUE` header metadata capture + native Markdown & numbered uppercase heading extraction without overriding filename-prefix RBAC tags.
- **CSV (`.csv`):** Atomic Markdown table serialization capped at `10,000` rows with column headers saved in `headings[]`, `row_count`, `column_count`, `page=1`, `page_count=1`.

## 2. Spot-Check Passage Comparison (`12 / 12 PASS`)

| ID | Doc / Format / Page | Section | Anchor | Token Retention | Headings | Status |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: |
| `SC-01` | `DOC-001` (.pdf, p.1) | Title / Company Hubs | `Ahmedabad` | **100.0%** | 4 | **PASS** |
| `SC-02` | `DOC-003` (.pdf, p.1) | Leave Policy Table (FY 2026-27) | `24 working days` | **100.0%** | 5 | **PASS** |
| `SC-03` | `DOC-004` (.pdf, p.1) | Superseded Archive Table (FY 2024-25) | `18 working days` | **100.0%** | 4 | **PASS** |
| `SC-04` | `DOC-010` (.pdf, p.1) | PO Spend Bands Table | `Finance Controller` | **100.0%** | 5 | **PASS** |
| `SC-05` | `DOC-011` (.pdf, p.2) | CERT-In 6-Hour Escalation | `CERT-In` | **100.0%** | 2 | **PASS** |
| `SC-06` | `DOC-005` (.docx, p.1) | Offboarding Revocation SLA | `30 minutes` | **100.0%** | 5 | **PASS** |
| `SC-07` | `DOC-009` (.docx, p.1) | 5-Point Rating Rubric Table | `55%` | **100.0%** | 5 | **PASS** |
| `SC-08` | `DOC-007` (.md, p.1) | 4. Rollback SLA & Trigger Criteria | `15 minutes` | **100.0%** | 6 | **PASS** |
| `SC-09` | `DOC-006` (.txt, p.1) | 2. STIPEND AMOUNT & APPROVED ITEMS | `18,000` | **100.0%** | 5 | **PASS** |
| `SC-10` | `DOC-008` (.csv, p.1) | GATE-11 / GATE-13 Rows | `GATE-11` | **100.0%** | 6 | **PASS** |
| `SC-11` | `DOC-002` (.md, p.1) | Ticket Priority SLA Table | `P1 - Critical` | **100.0%** | 4 | **PASS** |
| `SC-12` | `DOC-012` (.docx, p.1) | Four-Tier Classification Matrix | `RESTRICTED` | **100.0%** | 4 | **PASS** |

## 3. Verification Commands
```bash
cd enterprise-rag-assistant-main
.\.venv\Scripts\python.exe scripts\extract_and_validate_week02.py
.\.venv\Scripts\python.exe -m pytest tests/ -q
```

Full side-by-side snippets live in `data/extracted/week02_spot_check_comparison.csv`, per-file stats in `data/extracted/week02_extraction_summary.csv`, and extracted Week 03 handoff records in `data/extracted/week02_extracted_corpus.jsonl`.
