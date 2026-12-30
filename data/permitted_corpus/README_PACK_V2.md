# Week 01 Hybrid Enterprise RAG Corpus & Verification Pack (v2.0)

**Project:** Enterprise Intelligent Knowledge Assistant Using RAG, Transformers and Agentic AI  
**Student:** Yash Suresh Chaudhari (Enrollment No.: 2505102310003)  
**Institution:** Parul University — Faculty of IT & Computer Science, Dept. of MCA / M.Sc. DS  
**Host Organization:** Brainybeam Info-Tech PVT LTD, Ahmedabad (External Guide: Sagar Jasani)  
**Assigned:** 14 Dec 2026 | **Pack Version:** 2.0 Hybrid Edition (17 Dec 2026)

## Why a Hybrid 20-Document Enterprise Corpus?
A realistic enterprise RAG evaluation needs **both** strict security/version-conflict unit fixtures **and** real-world multi-hundred-page enterprise PDFs:
1. **Tier A — 12 Controlled Synthetic Multi-Format Docs (`corpus/synthetic_controlled/`):** Bundled locally (5 PDF, 3 DOCX, 2 MD, 1 TXT, 1 CSV) for deterministic RBAC isolation, cross-department HR/Finance checks, and `v1.0` vs `v2.0` policy conflict testing.
2. **Tier B — 8 Verified Real-World Open-License Enterprise PDFs (`corpus/public_reference/`):** Official public-domain / open-source / statutory PDFs (~30–50 MB, 1,000+ pages combined) covering Cybersecurity (`NIST CSF 2.0`, `NIST SP 800-61 Rev. 3`, `OWASP Top 10 for LLMs v2.0`), AI & Cloud Engineering (`NIST AI RMF 1.0`, `NIST AI 600-1 GenAI Profile`, `AWS Well-Architected Framework 2026`), Indian Enterprise Finance (`Infosys Integrated Annual Report 2025-26`), and Indian Regulatory Compliance (`CERT-In Cyber Security Directions FAQ`).

## Quick Start (Windows / Python 3.13)
```bash
# 1. Verify the bundled baseline + catalog + 45 golden questions immediately
python scripts/verify_week01_corpus.py --mode baseline

# 2. Download all 8 real-world open-license enterprise PDFs (~30-50 MB) & auto-register SHA-256 hashes
python scripts/fetch_and_register_public_docs.py

# 3. Verify the complete 20-document Hybrid Corpus
python scripts/verify_week01_corpus.py --mode full
```
