# Week 02 — Format-Specific Extraction, Headings, Page Numbers & Metadata Validation

- **Assigned:** `21 Dec 2026` | **Submitted:** `23 Dec 2026` | **Validated & Re-verified:** `24 Dec 2026`
- **Git Tag:** `week-02`
- **Task:** Extract text, headings, page numbers and metadata; implement format-specific extraction; preserve headings and page references; manually compare sampled extracted passages with original documents.

## Deliverables

| Artifact | Link |
| :--- | :--- |
| **Final Week 02 Report (Word)** | [Week02_RAG_Project_Report_Yash_Chaudhari_Final.docx](../../docs/week-02/Week02_RAG_Project_Report_Yash_Chaudhari_Final.docx) |
| **Week 02 Submission Bundle (ZIP)** | [Week02_Enterprise_RAG_Submission_Final.zip](../../docs/week-02/Week02_Enterprise_RAG_Submission_Final.zip) |
| **Task Summary (Markdown)** | [Week_02_Task_Extraction_Headings_Metadata_and_Validation.md](../../docs/week-02/Week_02_Task_Extraction_Headings_Metadata_and_Validation.md) |

## Extracted Outputs (Week 03 Handoff)

- [week02_extracted_corpus.jsonl](../../data/extracted/week02_extracted_corpus.jsonl) — `49` records (`23` text + `26` table; `24/24` Tier A tables + `2` sample tables)
- [week02_extraction_summary.csv](../../data/extracted/week02_extraction_summary.csv) — per-file metrics (`18` files, `4,698` clean words, `69` Tier A headings)
- [week02_spot_check_comparison.csv](../../data/extracted/week02_spot_check_comparison.csv) — `12 / 12 PASS` passage comparisons (`SC-01`–`SC-12`, `100.0%` mean token retention)
- [week02_spot_check_report.json](../../data/extracted/week02_spot_check_report.json) — machine-readable validation summary

## Validation Diagrams

### Extraction Pipeline
![Extraction Pipeline](../../docs/diagrams/fig_w2_1_extraction_pipeline.png)

### Corpus Heading & Table Coverage
![Corpus Heading & Table Coverage](../../docs/diagrams/fig_w2_2_corpus_coverage.png)

### Spot-Check Token Fidelity (`12/12 PASS`)
![Spot-Check Token Fidelity](../../docs/diagrams/fig_w2_3_spot_check_fidelity.png)

## Implementation & Verification

- [app/ingestion/loaders.py](../../app/ingestion/loaders.py) — heading-aware `PyMuPDF` + `pdfplumber` (`.pdf`), XML-order `.docx`, `.md` pipe-table splitting, `.txt`, and `.csv` loaders with clean `word_count`
- [scripts/extract_and_validate_week02.py](../../scripts/extract_and_validate_week02.py) — extraction + manifest parity + `SC-01`–`SC-12` spot-checks
- [tests/test_week02_extraction.py](../../tests/test_week02_extraction.py) — full suite: `93 passed, 1 warning in 16.00s`

```powershell
.\.venv\Scripts\python.exe scripts\extract_and_validate_week02.py
.\.venv\Scripts\python.exe -m pytest tests/ -q
```
