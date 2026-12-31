# Weekly Internship Task Submissions

This directory provides a single, consistent index for every weekly task submitted on the **Brainybeam Info-Tech PVT LTD** Intern Panel within this single repository. All source code, manifests, extracted datasets, reports, diagrams, and automated tests remain in their canonical project directories with **no duplicate binaries**.

| Field | Details |
| :--- | :--- |
| **Project Title** | Enterprise Intelligent Knowledge Assistant Using RAG, Transformers and Agentic AI |
| **Student** | Yash Suresh Chaudhari (`2505102310003`) — M.Sc. (Data Science), Sem IV, A.Y. 2026–2027 |
| **Institution** | Parul University, Vadodara |
| **Host Organization** | Brainybeam Info-Tech PVT LTD, Ahmedabad |
| **External Guide** | Mr. Sagar Jasani (Project Manager) |
| **Internal Guide** | `[To Be Assigned by Project Coordinator]` |

## Weekly Progress Tracker

| Week | Assigned | Task Summary | Key Verification Result | Index & Tag |
| :---: | :---: | :--- | :--- | :--- |
| **Week 01** | `14 Dec 2026` | Collect permitted enterprise documents, define supported formats, access boundaries, exclusions, and representative Q&A set | `20` manifest docs (`12` Tier A + `8` Tier B), `10` exclusions, `45` golden Q&A, `85` checks `PASS`, `87 passed` pytest snapshot | [week-01/](week-01/README.md) · tag `week-01` |
| **Week 02** | `21 Dec 2026` | Extract text, headings, page numbers & metadata; implement format-specific loaders; validate sampled passages against originals | `18` files, `49` parts (`23` text + `26` table), `24/24` Tier A tables, `69` headings, `4,698` clean words, `12/12 PASS` (`100.0%`), `93 passed` pytest | [week-02/](week-02/README.md) · tag `week-02` |
| **Week 03** | `28 Dec 2026` | Compare chunk sizes and overlap using labeled evidence passages; measure retrieval recall and context fragmentation | `8` configs × `3` retrievers, `19` Qs / `40` verbatim passages (`v2.0`); `900/150` ★ hits `90.9%` R@5, `89.8%` R@3, `30.5%` EvP@5, `0.0%` splits, `100.0%` tbl headers (`1800/0` raw comp `80.45` on compact `15/17` unsplit pages), `96 passed` pytest | [week-03/](week-03/README.md) · tag `week-03` |

## Major Project Documentation

- [Major Project Report (.docx)](../docs/major-report/Enterprise_Intelligent_Knowledge_Assistant_Project_Report.docx)
- [Major Project Report (.md)](../docs/major-report/PROJECT_REPORT.md)
- [Full Docs Index](../docs/README.md) · [Architecture & System Diagrams](../docs/diagrams/)
