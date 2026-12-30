# Week 01 — Permitted Corpus, Formats & Access Boundaries

- **Assigned:** `14 Dec 2026`
- **Git Tag:** `week-01`
- **Task:** Collect permitted enterprise documents, define supported formats and document access boundaries, inventory documents with owner/format/version/access scope, define a representative question set, and exclude unauthorized content.

## Deliverables

| Artifact | Link |
| :--- | :--- |
| **Final Week 01 Report (Word — primary)** | [Week01_RAG_Project_Report_Yash_Chaudhari_Final.docx](../../docs/week-01/Week01_RAG_Project_Report_Yash_Chaudhari_Final.docx) |
| **Inventory & Q&A Matrix (Excel)** | [Week01_Document_Inventory_and_QA_Matrix_Final.xlsx](../../docs/week-01/Week01_Document_Inventory_and_QA_Matrix_Final.xlsx) |
| **Week 01 Submission Bundle (ZIP)** | [Week01_Enterprise_RAG_Submission_Final.zip](../../docs/week-01/Week01_Enterprise_RAG_Submission_Final.zip) |
| **Task Summary (Markdown)** | [Week_01_Task_Enterprise_Corpus_Inventory_and_Access_Boundaries.md](../../docs/week-01/Week_01_Task_Enterprise_Corpus_Inventory_and_Access_Boundaries.md) |

## Corpus, Manifest & Policy Files

- **Inventory Manifests:** [document_inventory.csv](../../data/manifest/document_inventory.csv) · [public_reference_catalog.csv](../../data/manifest/public_reference_catalog.csv) · [exclusion_log.csv](../../data/manifest/exclusion_log.csv)
- **Access Boundary Policies:** [access_boundary_policy.yaml](../../data/manifest/access_boundary_policy.yaml) · [access_boundary_policy.json](../../data/manifest/access_boundary_policy.json)
- **Live Sample Corpus Inventory:** [corpus_inventory.json](../../data/corpus_inventory.json)
- **Golden Benchmark (45 Questions):** [golden_questions.json](../../data/eval/golden_questions.json)
- **Permitted Corpus Pack (12 Tier A docs + public ref catalog):** [data/permitted_corpus/](../../data/permitted_corpus/)

## Verification Scripts & Tests

- [scripts/verify_week01_corpus.py](../../scripts/verify_week01_corpus.py) — `85` automated checks → `PASS (0 errors, 0 secret/PII hits, 0 duplicates)`
- [scripts/fetch_and_register_public_docs.py](../../scripts/fetch_and_register_public_docs.py)
- [tests/test_corpus_inventory.py](../../tests/test_corpus_inventory.py)

```powershell
.\.venv\Scripts\python.exe scripts\verify_week01_corpus.py --mode baseline
.\.venv\Scripts\python.exe -m pytest tests/test_corpus_inventory.py -v
```
