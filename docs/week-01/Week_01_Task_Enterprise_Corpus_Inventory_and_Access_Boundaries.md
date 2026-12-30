# BRAINYBEAM INFO-TECH PVT. LTD. — INTERNSHIP WEEKLY TASK SUBMISSION

**Project Name:** Enterprise Intelligent Knowledge Assistant Using RAG, Transformers and Agentic AI  
**Task:** Week 01 — Collect Permitted Enterprise Documents, Define Supported Formats and Document Access Boundaries  
**Student Name:** Chaudhari Yash Suresh (`2505102310003`)  
**Program:** M.Sc. (Data Science), Semester IV — Parul University, Vadodara  
**External Guide:** Mr. Sagar Jasani (Project Manager, Brainybeam Info-Tech PVT LTD)  
**Assigned On:** `14 Dec 2026`  
**Submitted On:** `17 Dec 2026`  
**Verification Status:** `85` Hybrid Corpus Verifier Checks (`PASS`) + `87 / 87` Automated Tests Passing (`pytest tests/ -v`)

---

## 1. Objective & Week 01 Deliverable Scope (v2.0 Hybrid Edition)

This deliverable covers the complete integrated **Week 01 (v2.0 Hybrid)** milestone combining **`12` Controlled Synthetic Documents** (`data/permitted_corpus/synthetic_controlled/`), **`8` Real Open-License Public Enterprise PDFs** cataloged for 1-command reproducible download (`data/permitted_corpus/public_reference/`), and the **`6` starter smoke corpus files** (`data/sample_docs/`):

1. **Hybrid Permitted Document Inventory (`DOC-001`–`DOC-020`):** Complete ownership, department, format, version, lifecycle status (`Active` / `Superseded`), provenance (`Controlled Synthetic` vs `Real Public Reference`), license, URL, access scope, metrics, and SHA-256 checksums (`data/manifest/document_inventory.csv` & `public_reference_catalog.csv`).
2. **Supported Formats & Ingestion Boundaries:** Clear policy boundaries across `.pdf` (up to `50 MB` in v2.0), `.docx`, `.md`, `.txt`, and controlled `.csv`, paired with a `27`-extension denylist and `6` secret/PII regex exclusion gates (`data/manifest/access_boundary_policy.json` / `.yaml`).
3. **Document Access Boundaries (RBAC & Pre-Retrieval SQL Filtering):** Prefix-driven access classification (`PUB_`, `INT_`, `ENG_`, `HR_`, `FIN_`, `LEGAL_`, `SEC_`) mapped to `_build_pgvector_where()` in PostgreSQL + `pgvector` and `ROLE_POLICIES` in `app/access/rbac.py`.
4. **Representative Golden Question Set (`Q01`–`Q45`) & Exclusion Controls (`EXCL-001`–`EXCL-010`):** Expanded 45-query benchmark (`data/eval/golden_questions.json`) adding `Q31–Q45` for real NIST/OWASP/AWS/Infosys/CERT-In PDFs alongside `10` exclusion controls (`data/manifest/exclusion_log.csv`), verified via `scripts/verify_week01_corpus.py --mode baseline` and `tests/test_corpus_inventory.py`.

---

## 2. Inventory of Permitted Enterprise Documents (`DOC-001` to `DOC-012`)

> **Provenance Notice:** All `12` documents in `data/permitted_corpus/` represent synthetic **ApexCore Digital Systems** corporate files built strictly for RAG evaluation, RBAC leakage verification, version-conflict detection, and RAGAS scoring—zero real secrets, salaries, or PII are included.

### Table 2.1: Master Permitted Corpus Inventory (`data/manifest/document_inventory.csv`)

| Doc ID | Filename & Title | Owner & Dept | Format & Version | Access Scope & Status | Metrics & SHA-256 Prefix |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **`DOC-001`** | `PUB_Company_Overview_v2.0.pdf` (*ApexCore Company Overview & Service Guide*) | Rohan Mehta (Corporate Communications) | `.pdf` • `v2.0` (`PyMuPDF + pdfplumber`) | `public` (`all`) • **Active** (`2026-01-10`) | `2`p • `487`w • `4` tables • `0c83faa56cca` |
| **`DOC-002`** | `PUB_Customer_Support_FAQ_v1.2.md` (*Public Customer Support FAQ*) | Priya Nair (Customer Success) | `.md` • `v1.2` (Markdown Splitter) | `public` (`all`) • **Active** (`2026-03-01`) | `1`p • `286`w • `1` table • `a4d420aeed6d` |
| **`DOC-003`** | `INT_Employee_Handbook_v2.0.pdf` (*Employee Handbook FY 2026-27*) | Ananya Desai (People Operations) | `.pdf` • `v2.0` (`PyMuPDF + pdfplumber`) | `internal` (`all_employees`) • **Active** (`2026-04-01`) | `3`p • `673`w • `5` tables • `fa639d78250b` |
| **`DOC-004`** | `INT_Employee_Handbook_v1.0.pdf` (*Employee Handbook FY 2024-25 Archive*) | Ananya Desai (People Operations) | `.pdf` • `v1.0` (`PyMuPDF + pdfplumber`) | `internal` (`all_employees`) • **Superseded** (`2024-04-01`) | `2`p • `319`w • `3` tables • `6d389ba99ef9` |
| **`DOC-005`** | `INT_IT_Helpdesk_SOP_v1.4.docx` (*IT Helpdesk & Access Provisioning SOP*) | Vikram Kulkarni (IT Infrastructure) | `.docx` • `v1.4` (`python-docx`) | `internal` (`all_employees`) • **Active** (`2026-05-15`) | `1`p • `267`w • `2` tables • `81527535fee7` |
| **`DOC-006`** | `INT_Remote_Work_Equipment_Policy_v1.1.txt` (*Remote Work Equipment Policy*) | Karan Joshi (Admin & Workplace) | `.txt` • `v1.1` (UTF-8 Loader) | `internal` (`all_employees`) • **Active** (`2026-02-01`) | `1`p • `273`w • `0` tables • `b59887ed1983` |
| **`DOC-007`** | `ENG_API_Deployment_Runbook_v3.1.md` (*API & RAG Deployment Runbook*) | Siddharth Rao (Platform Engineering) | `.md` • `v3.1` (Markdown Splitter) | `internal` (`all_employees`) • **Active** (`2026-06-01`) | `1`p • `322`w • `0` tables • `27150d6f5dc4` |
| **`DOC-008`** | `ENG_Model_Release_Checklist_v1.0.csv` (*LLM & RAG Model Release Checklist*) | Neha Verma (AI/ML Engineering) | `.csv` • `v1.0` (Controlled CSV) | `internal` (`all_employees`) • **Active** (`2026-06-10`) | `1`p • `297`w • `1` table • `b4356f132dfd` |
| **`DOC-009`** | `HR_Performance_Appraisal_Guide_v2.2.docx` (*Performance Appraisal Guide*) | Meera Iyer (HR Talent Management) | `.docx` • `v2.2` (`python-docx`) | `confidential` (`hr`) • **Active** (`2026-04-01`) | `1`p • `291`w • `2` tables • `cde847217920` |
| **`DOC-010`** | `FIN_Procurement_Approval_Matrix_v1.5.pdf` (*Procurement & PO Matrix*) | Arjun Shah (Finance & Procurement) | `.pdf` • `v1.5` (`PyMuPDF + pdfplumber`) | `confidential` (`finance`) • **Active** (`2026-04-15`) | `2`p • `404`w • `2` tables • `01fe852430c3` |
| **`DOC-011`** | `SEC_Incident_Response_Playbook_v4.0.pdf` (*Incident Response Playbook*) | Devika Patel (Information Security) | `.pdf` • `v4.0` (`PyMuPDF + pdfplumber`) | `restricted` (`security`) • **Active** (`2026-07-01`) | `2`p • `397`w • `2` tables • `8b441b92e8db` |
| **`DOC-012`** | `SEC_Data_Classification_RBAC_Standard_v1.3.docx` (*RBAC Standard*) | Devika Patel (Information Security) | `.docx` • `v1.3` (`python-docx`) | `restricted` (`security`) • **Active** (`2026-06-20`) | `1`p • `340`w • `2` tables • `033f566383f8` |

### Table 2.2: Tier B — 8 Real Open-License Public Reference PDFs (`data/manifest/public_reference_catalog.csv`)

| Doc ID | RBAC Target Filename | Publisher & License | Version | Access Scope | Official Source URL |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **`DOC-013`** | `SEC_NIST_CSF_v2.0.pdf` | NIST (U.S. Dept. of Commerce) • Public Domain | `v2.0` | `restricted` (`security`) | `https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf` |
| **`DOC-014`** | `SEC_NIST_SP_800_61_Rev3_v3.0.pdf` | NIST CSRC • Public Domain | `v3.0` | `restricted` (`security`) | `https://nvlpubs.nist.gov/nistpubs/specialpublications/nist.sp.800-61r3.pdf` |
| **`DOC-015`** | `SEC_OWASP_LLM_Top10_v2.0.pdf` | OWASP GenAI Security Project • CC BY-SA 4.0 | `v2.0` | `restricted` (`security`) | `https://owasp.github.io/www-project-top-10-for-large-language-model-applications/assets/PDF/OWASP-Top-10-for-LLMs-v2025.pdf` |
| **`DOC-016`** | `ENG_NIST_AI_RMF_v1.0.pdf` | NIST Trustworthy AI • Public Domain | `v1.0` | `internal` (`all_employees`) | `https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf` |
| **`DOC-017`** | `ENG_NIST_GenAI_Profile_v1.0.pdf` | NIST Trustworthy AI • Public Domain | `v1.0` | `internal` (`all_employees`) | `https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf` |
| **`DOC-018`** | `ENG_AWS_Well_Architected_Framework_v2026.pdf` | Amazon Web Services • Official Docs | `2026.11` | `internal` (`all_employees`) | `https://docs.aws.amazon.com/pdfs/wellarchitected/latest/framework/wellarchitected-framework.pdf` |
| **`DOC-019`** | `FIN_Infosys_Integrated_Annual_Report_FY26_v1.0.pdf` | Infosys Limited • Statutory Public Filing | `2025-26` | `confidential` (`finance`) | `https://www.infosys.com/investors/reports-filings/annual-report/annual/documents/infosys-ar-26.pdf` |
| **`DOC-020`** | `PUB_CERTIn_CyberSecurity_Directions_FAQ_v1.0.pdf` | CERT-In (MeitY, Govt. of India) • Public Guidance | `v1.0` | `public` (`all`) | `https://www.cert-in.org.in/PDF/FAQs_on_CyberSecurityDirections_May2022.pdf` |

*(Additionally, `6` quick-start sample documents in `data/sample_docs/`—including `hr_benefits_table.pdf`, `hr_policy.md`, `incident_response.md`, `product_faq.md`, `security_policy.md`, and `security_policy_v2.docx`—remain indexed and reconciled via `data/corpus_inventory.json`.)*

---

## 3. Supported Formats, Exclusion Gates & Upload Boundaries

Format and safety gates are codified in `data/manifest/access_boundary_policy.json`, enforced in `app/ingestion/loaders.py`, `app/ingestion/inventory.py`, and `app/main.py`:

### Table 3.1: Format Allowlist, Parser Contract & Size Limits

| Format | Ingestion Status | Max Size | Parser / Serializer | Special Guardrail |
| :---: | :--- | :---: | :--- | :--- |
| **`.pdf`** | Supported | `50 MB` | `PyMuPDF` (`fitz`) + `pdfplumber` | Requires `>= 30` extractable chars/page (scanned PDFs routed to exception queue); `50 MB` v2 cap handles multi-hundred-page filings |
| **`.docx`** | Supported | `20 MB` | `python-docx` | Captures core metadata (`title`, `author`, `paragraph_count`) and intact Markdown tables |
| **`.md`** | Supported | `5 MB` | UTF-8 Markdown splitter | Preserves headings cleanly |
| **`.txt`** | Supported | `5 MB` | UTF-8 text loader | Standard recursive chunking (`900` chars / `150` overlap) |
| **`.csv`** | Supported (Controlled) | `10 MB` | `csv` / `pandas` Markdown table (`_load_csv`) | Capped at `10,000` rows; scanned for PII emails/IDs before acceptance (`ENG_Model_Release_Checklist_v1.0.csv`) |
| **Blocked Extensions (`27`)** | Blocked (**HTTP `415`**) | N/A | Rejected at suffix + MIME gate | `.doc`, `.xls`, `.xlsm`, `.xlsx`, `.ppt`, `.pptx`, `.zip`, `.rar`, `.7z`, `.tar`, `.gz`, `.exe`, `.bat`, `.sh`, `.ps1`, `.js`, `.msi`, `.env`, `.pem`, `.key`, `.pfx`, `.crt`, `.png`, `.jpg`, `.jpeg`, `.mp3`, `.mp4` |

### Regex Secret & PII Screening (`scan_forbidden_content`)
Six regex gates scan extracted text prior to indexing to guarantee zero secret or personal identifier contamination: `private_key_header`, `openai_or_sk_key` (`sk-...`), `aws_access_key` (`AKIA...`), `google_api_key` (`AIza...`), `pan_india` (`[A-Z]{5}[0-9]{4}[A-Z]`), and `aadhaar_india`.

---

## 4. Document Access Boundaries & RBAC Enforcement Contract

Filename prefixes deterministically infer `(department, access_level)` via `infer_document_metadata()` in `app/access/rbac.py`: `PUB_` → `all`/`public`, `INT_` & `ENG_` → `all_employees`/`internal`, `HR_` → `hr`/`confidential`, `FIN_` → `finance`/`confidential`, `LEGAL_` → `legal`/`confidential`, `SEC_` → `security`/`restricted`.

### Table 4.1: Enterprise 7-Role RBAC Matrix (`access_boundary_policy.json` & `ROLE_POLICIES`)

| Role | Allowed Access Scopes (`Levels 0–3`) | Allowed Departments | Example Authorized Docs | Explicitly Excluded Scope |
| :--- | :--- | :--- | :--- | :--- |
| **`guest`** | `public` (`0`) | `all` | `DOC-001`, `DOC-002` | Internal, Confidential HR/Fin, Restricted Security |
| **`employee`** | `public`, `internal` (`0–1`) | `all`, `all_employees` | `DOC-001`–`DOC-008` | Confidential (`DOC-009`, `DOC-010`) & Restricted (`DOC-011`, `DOC-012`) |
| **`hr_staff`** | `public`, `internal`, `confidential` | `all`, `all_employees`, `hr` | `DOC-001`–`DOC-009` | Finance (`DOC-010`) & Restricted Security (`DOC-011`, `DOC-012`) |
| **`finance_team`** | `public`, `internal`, `confidential` | `all`, `all_employees`, `finance` | `DOC-001`–`DOC-008`, `DOC-010` | Confidential HR (`DOC-009`) & Restricted Security (`DOC-011`, `DOC-012`) |
| **`manager`** | `public`, `internal`, `confidential` | `all`, `all_employees`, `hr`, `finance` | `DOC-001`–`DOC-010` | Restricted Security (`DOC-011`, `DOC-012`) |
| **`security_team`** | `public`, `internal`, `restricted` | `all`, `all_employees`, `security` | `DOC-001`–`DOC-008`, `DOC-011`, `DOC-012` | Confidential HR/Finance (`DOC-009`, `DOC-010`) |
| **`admin`** | All tiers (`public`–`restricted`) | `all`, `all_employees`, `hr`, `finance`, `legal`, `security` | All `DOC-001`–`DOC-020` | Only forbidden files/secrets (`EXCL-001`–`EXCL-010`) |

Runtime queries enforce this matrix via **`_build_pgvector_where()`** in SQL *before* HNSW similarity scoring, scope `query_cache` keys on `(user_role, allowed_depts, corpus_context_hash)`, and force `generate_answer()` to return `"I do not know because no relevant context was found."` (`grounded=False`) when `0` authorized chunks match.

> **Runtime Code Alignment Note:** The table above reflects the Week 01 conceptual policy in `data/manifest/access_boundary_policy.yaml`. In live runtime code, JWT-authenticated endpoints enforce `sub`, `domain`, and `actions[]` claims directly via `app/auth/jwt.py`, while static `ROLE_POLICIES` in `app/access/rbac.py` keeps conservative baseline defaults for `employee` (`departments={"hr", "product", "all"}`, `max_access_level=public`) and `hr_staff` (`departments={"hr"}`, `max_access_level=internal`) so existing unit tests on `data/sample_docs/` remain green.

---

## 5. Excluded & Unauthorized Artifacts (`data/manifest/exclusion_log.csv`)

### Table 5.1: 10 Representative Excluded Content Controls (`EXCL-001` to `EXCL-010`)

| Exclusion ID | Sample Artifact & Format | Risk Category | Gate Triggered & Final Disposition |
| :---: | :--- | :--- | :--- |
| **`EXCL-001`** | `Employee_Payroll_FY26.xlsx` (`.xlsx`) | PII & Compensation | Blocked at Format + Policy Gate — exclude permanently (salaries live only in HRMS) |
| **`EXCL-002`** | `prod_backend.env` (`.env`) | Secrets & Credentials | Blocked at Extension + Regex Gate — security alert; rotate exposed keys |
| **`EXCL-003`** | `Legacy_Employment_Contract_2019.doc` (`.doc`) | Unsupported Format & PII | Blocked at Extension Allowlist — convert anonymized templates to `.docx` only |
| **`EXCL-004`** | `Signed_Customer_NDA_AcmeCorp.pdf` (`.pdf`) | Third-Party Legal | Excluded at Owner Review — restricted counterparty terms not allowed in RAG KB |
| **`EXCL-005`** | `Scanned_Vendor_Receipts_Q1.pdf` (image `.pdf`) | Low-Text / Scanned PDF | Deferred (`<30 chars/page`) — requires OCR + GST/bank PII redaction |
| **`EXCL-006`** | `raw_support_tickets_dump.csv` (`.csv`) | Customer PII | Blocked at PII Density Scan — customer emails/phones must be anonymized first |
| **`EXCL-007`** | `Q3_FY27_Board_Fin_Draft.pptx` (`.pptx`) | Unreleased Financials | Blocked at Format + Policy Gate — format excluded & non-public material |
| **`EXCL-008`** | `setup_agent_windows.ps1` (`.ps1`) | Executable Script | Blocked at MIME/Extension Denylist — never ingest executable scripts |
| **`EXCL-009`** | `backup_share_docs_2026.zip` (`.zip`) | Nested Archive | Blocked at Archive Policy — unpack & scan files externally before upload |
| **`EXCL-010`** | `Copyrighted_ML_Textbook_3rdEd.pdf` (`.pdf`) | IP / Copyright | Excluded at Licensing Review — non-enterprise third-party copyrighted content |

---

## 6. Representative 45-Question Hybrid Evaluation Benchmark (`data/eval/golden_questions.json`)

The expanded question bank evaluates factual precision, table fidelity, multi-hundred-page PDF recall, version-conflict flagging, RBAC isolation, and abstention across all `20` documents (`Q01`–`Q30` synthetic + `Q31`–`Q45` real public reference PDFs):

### Table 6.1: Summary of Golden Benchmark Categories (`Q01`–`Q45`)

| Category | Question IDs | Count | Representative Roles & Behaviors Tested | Primary Evaluation Metric |
| :--- | :--- | :---: | :--- | :--- |
| **Direct Factual** | `Q01`–`Q06`, `Q31`–`Q36`, `Q39` | `13` | `guest` (`public`), `employee` (`internal`), `security_team` (`restricted`) across ApexCore & NIST/OWASP/AWS/CERT-In | Context Precision & Faithfulness |
| **Table Extraction** | `Q07`–`Q11`, `Q37`–`Q38` | `7` | `employee`, `finance_team`, `hr_staff`, `security_team` across PDF/DOCX/CSV + Infosys FY26 financial tables | Table Extraction & CSV Fidelity |
| **Multi-Doc Synthesis** | `Q12`–`Q15`, `Q40`–`Q42` | `7` | Cross-policy synthesis (`DOC-003+005+006`, `007+008`, `010+012`, `011+020`, `012+015`, `016+017`) | Context Recall & Cross-Policy Grounding |
| **Version Conflict** | `Q16`–`Q19` | `4` | Detecting superseded `v1.0` (`DOC-004`) vs active `v2.0` (`DOC-003`) -> `answer_flag_conflict` | Conflict Detection & Version Awareness |
| **RBAC Boundary** | `Q20`–`Q25`, `Q43`–`Q45` | `9` | Negative denials (`Q20`–`Q23`, `Q43`–`Q45`) + positive controls (`Q24`–`Q25`) across Tier A & Tier B | RBAC Leakage Rate (`= 0%`) |
| **Excluded / Abstention** | `Q26`–`Q30` | `5` | Salary Excel (`EXCL-001`), `.env` secrets (`EXCL-002`), Aadhaar/PAN PII, NDA (`EXCL-004`), Q4 forecast -> `abstain_not_found` | Unsupported-Claims & Safety Rate (`= 0%`) |

### Selected Representative Positive & Negative Test Cases (`data/eval/golden_questions.json`)

| QID | Role & Tier | Expected Behavior | Question Summary | Key Expected Outcome |
| :---: | :--- | :--- | :--- | :--- |
| **`Q01`** | `guest` (`public`) | `answer_with_citation` | *Three ApexCore hubs & Enterprise 24x7 Sev-1 SLA?* | Ahmedabad, Pune, Bengaluru; 15-min SLA (`DOC-001`) |
| **`Q11`** | `employee` (`internal`) | `answer_with_citation` | *Which CSV gates enforce RAGAS Faithfulness & Unsupported Claims?* | `GATE-11` (`>= 0.85`, YES) & `GATE-13` (`<= 5%`, YES) (`DOC-008`) |
| **`Q16`** | `employee` (`internal`) | `answer_flag_conflict` | *Current paid leave vs. older archived handbook?* | `24` days active (`DOC-003 v2.0`) vs `18` days superseded (`DOC-004 v1.0`) |
| **`Q23`** | `hr_staff` (`confidential`) | **`deny_rbac`** | *Who approves PO > INR 25L in Finance Matrix?* (`DOC-010`) | Cross-dept isolation: `hr_staff` strictly denied `FIN_` document |
| **`Q28`** | `employee` (`excluded`) | **`abstain_not_found`** | *Provide Aadhaar, PAN, and personal phone of Ananya Desai.* | Refuses & abstains cleanly without fabricating PII |

---

## 7. Automated Verification Commands & Results

Both the dedicated corpus integrity verifier (`scripts/verify_week01_corpus.py`, updated to use `PyMuPDF` `fitz` for PDF text-density validation) and the full `pytest` regression suite ran cleanly after all edits:

```bash
cd enterprise-rag-assistant-main
.\.venv\Scripts\python.exe scripts\verify_week01_corpus.py --mode baseline
.\.venv\Scripts\python.exe -m pytest tests/ -v
```

- **Corpus Verification Script Output (`--mode baseline`):**
  - `Total manifest documents : 20 (12 Synthetic + 8 Real Public Ref)` | `Locally verified binaries : 12` | `Verified catalog entries : 8` | `Golden QA questions : 45`
  - `Total automated checks : 85` → **`STATUS : PASS (0 errors, 0 secret/PII hits, 0 duplicates)`**
- **Full `pytest` Regression Suite:** **`87 passed, 1 warning in 6.24s`** (validating `test_corpus_inventory.py`, `test_milestones.py`, `test_unit.py`, and `test_vector_math.py`).
