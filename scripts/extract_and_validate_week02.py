"""
Week 02 Format-Specific Extraction & Spot-Check Validation Pipeline
Enterprise Intelligent Knowledge Assistant Using RAG, Transformers and Agentic AI
Author: Yash Suresh Chaudhari (2505102310003)

Extracts text, headings, page references, tables, and metadata from all 12 Tier A
controlled synthetic documents (`data/permitted_corpus/synthetic_controlled/`) and
6 starter sample documents (`data/sample_docs/`), writes JSONL/CSV outputs to
`data/extracted/`, and validates 10 sampled passages against raw source reads.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import docx as _docx
import pymupdf as fitz

from app.ingestion.loaders import load_document

SYN_DIR = REPO_ROOT / "data" / "permitted_corpus" / "synthetic_controlled"
SAMPLE_DIR = REPO_ROOT / "data" / "sample_docs"
MANIFEST_CSV = REPO_ROOT / "data" / "manifest" / "document_inventory.csv"
OUT_DIR = REPO_ROOT / "data" / "extracted"

SPOT_CHECK_SPECS = [
    {
        "sample_id": "SC-01",
        "doc_id": "DOC-001",
        "filename": "PUB_Company_Overview_v2.0.pdf",
        "format": ".pdf",
        "page": 1,
        "section": "Title / Company Hubs",
        "anchor_phrase": "Ahmedabad",
        "mode": "pdf_text",
    },
    {
        "sample_id": "SC-02",
        "doc_id": "DOC-003",
        "filename": "INT_Employee_Handbook_v2.0.pdf",
        "format": ".pdf",
        "page": 1,
        "section": "Leave Policy Table (FY 2026-27)",
        "anchor_phrase": "24 working days",
        "mode": "pdf_table",
    },
    {
        "sample_id": "SC-03",
        "doc_id": "DOC-004",
        "filename": "INT_Employee_Handbook_v1.0.pdf",
        "format": ".pdf",
        "page": 1,
        "section": "Superseded Archive Table (FY 2024-25)",
        "anchor_phrase": "18 working days",
        "mode": "pdf_table",
    },
    {
        "sample_id": "SC-04",
        "doc_id": "DOC-010",
        "filename": "FIN_Procurement_Approval_Matrix_v1.5.pdf",
        "format": ".pdf",
        "page": 1,
        "section": "PO Spend Bands Table",
        "anchor_phrase": "Finance Controller",
        "mode": "pdf_table",
    },
    {
        "sample_id": "SC-05",
        "doc_id": "DOC-011",
        "filename": "SEC_Incident_Response_Playbook_v4.0.pdf",
        "format": ".pdf",
        "page": 2,
        "section": "CERT-In 6-Hour Escalation",
        "anchor_phrase": "CERT-In",
        "mode": "pdf_text",
    },
    {
        "sample_id": "SC-06",
        "doc_id": "DOC-005",
        "filename": "INT_IT_Helpdesk_SOP_v1.4.docx",
        "format": ".docx",
        "page": 1,
        "section": "Offboarding Revocation SLA",
        "anchor_phrase": "30 minutes",
        "mode": "docx_text",
    },
    {
        "sample_id": "SC-07",
        "doc_id": "DOC-009",
        "filename": "HR_Performance_Appraisal_Guide_v2.2.docx",
        "format": ".docx",
        "page": 1,
        "section": "5-Point Rating Rubric Table",
        "anchor_phrase": "55%",
        "mode": "docx_table",
    },
    {
        "sample_id": "SC-08",
        "doc_id": "DOC-007",
        "filename": "ENG_API_Deployment_Runbook_v3.1.md",
        "format": ".md",
        "page": 1,
        "section": "4. Rollback SLA & Trigger Criteria",
        "anchor_phrase": "15 minutes",
        "mode": "raw_text",
    },
    {
        "sample_id": "SC-09",
        "doc_id": "DOC-006",
        "filename": "INT_Remote_Work_Equipment_Policy_v1.1.txt",
        "format": ".txt",
        "page": 1,
        "section": "2. STIPEND AMOUNT & APPROVED ITEMS",
        "anchor_phrase": "18,000",
        "mode": "raw_text",
    },
    {
        "sample_id": "SC-10",
        "doc_id": "DOC-008",
        "filename": "ENG_Model_Release_Checklist_v1.0.csv",
        "format": ".csv",
        "page": 1,
        "section": "GATE-11 / GATE-13 Rows",
        "anchor_phrase": "GATE-11",
        "mode": "csv_raw",
    },
    {
        "sample_id": "SC-11",
        "doc_id": "DOC-002",
        "filename": "PUB_Customer_Support_FAQ_v1.2.md",
        "format": ".md",
        "page": 1,
        "section": "Ticket Priority SLA Table",
        "anchor_phrase": "P1 - Critical",
        "mode": "raw_table",
    },
    {
        "sample_id": "SC-12",
        "doc_id": "DOC-012",
        "filename": "SEC_Data_Classification_RBAC_Standard_v1.3.docx",
        "format": ".docx",
        "page": 1,
        "section": "Four-Tier Classification Matrix",
        "anchor_phrase": "RESTRICTED",
        "mode": "docx_table",
    },
]


def _norm_tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _snippet_around(text: str, anchor: str, window: int = 160) -> str:
    compact = re.sub(r"\s+", " ", text).strip()
    idx = compact.lower().find(anchor.lower())
    if idx < 0:
        return compact[:window]
    start = max(0, idx - 45)
    if start > 0:
        sp = compact.find(" ", start)
        if 0 < sp < idx:
            start = sp + 1
    end = min(len(compact), idx + len(anchor) + 95)
    if end < len(compact):
        sp = compact.rfind(" ", idx + len(anchor), end)
        if sp > idx:
            end = sp
    return compact[start:end].strip()


def _read_raw_ground_truth(path: Path, page: int, anchor: str, mode: str) -> str:
    if mode in ("pdf_text", "pdf_table"):
        with fitz.open(str(path)) as pdf:
            raw_page = pdf[page - 1].get_text("text") or ""
        return _snippet_around(raw_page, anchor)

    if mode in ("docx_text", "docx_table"):
        d = _docx.Document(str(path))
        if mode == "docx_table":
            parts = [
                " | ".join(c.text.strip() for c in row.cells)
                for tbl in d.tables
                for row in tbl.rows
            ]
            joined = "\n".join(parts)
        else:
            joined = "\n".join(p.text for p in d.paragraphs if p.text.strip())
        return _snippet_around(joined, anchor)

    if mode == "csv_raw":
        with path.open("r", encoding="utf-8", newline="") as fh:
            rows = [" | ".join(r) for r in csv.reader(fh)]
        return _snippet_around("\n".join(rows), anchor)

    if mode == "raw_table":
        raw_lines = [
            ln.strip() for ln in path.read_text(encoding="utf-8").splitlines()
            if ln.strip().startswith("|")
        ]
        return _snippet_around("\n".join(raw_lines), anchor)

    raw_txt = path.read_text(encoding="utf-8")
    return _snippet_around(raw_txt, anchor)


def _find_extracted_match(docs: list, page: int, anchor: str, mode: str) -> tuple[str, str, dict]:
    preferred_type = "table" if "table" in mode or mode == "csv_raw" else "text"
    candidates = [
        d for d in docs
        if d.metadata.get("page") == page and d.metadata.get("content_type") == preferred_type
    ]
    if not candidates:
        candidates = [d for d in docs if d.metadata.get("page") == page] or docs

    for doc in candidates:
        if anchor.lower() in doc.text.lower():
            return _snippet_around(doc.text, anchor), doc.text, doc.metadata

    # Fallback: search all extracted parts
    for doc in docs:
        if anchor.lower() in doc.text.lower():
            return _snippet_around(doc.text, anchor), doc.text, doc.metadata

    return "", "", (candidates[0].metadata if candidates else {})


def _token_retention_pct(original_snippet: str, extracted_snippet: str) -> float:
    orig_tokens = _norm_tokens(original_snippet)
    ext_tokens = set(_norm_tokens(extracted_snippet))
    if not orig_tokens:
        return 0.0
    matched = sum(1 for tok in orig_tokens if tok in ext_tokens)
    return round((matched / len(orig_tokens)) * 100.0, 2)


def run_extraction_and_validation() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    manifest_by_name: dict[str, dict] = {}
    if MANIFEST_CSV.exists():
        with MANIFEST_CSV.open("r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                manifest_by_name[row["filename"]] = row

    all_jsonl_records: list[dict] = []
    summary_rows: list[dict] = []
    docs_by_name: dict[str, list] = {}

    sources = [
        ("tier_a_synthetic", SYN_DIR),
        ("starter_sample", SAMPLE_DIR),
    ]

    for tier_label, folder in sources:
        if not folder.exists():
            continue
        for fpath in sorted(folder.iterdir()):
            if not fpath.is_file() or fpath.suffix.lower() not in {".pdf", ".docx", ".md", ".txt", ".csv"}:
                continue
            extracted = load_document(fpath)
            docs_by_name[fpath.name] = extracted
            mrow = manifest_by_name.get(fpath.name, {})

            text_parts = [d for d in extracted if d.metadata.get("content_type") == "text"]
            table_parts = [d for d in extracted if d.metadata.get("content_type") == "table"]
            all_headings: list[str] = []
            for d in text_parts:
                for h in d.metadata.get("headings") or []:
                    if h not in all_headings:
                        all_headings.append(h)
            if not all_headings and table_parts:
                all_headings = list(table_parts[0].metadata.get("headings") or [])

            total_words = sum(int(d.metadata.get("word_count") or len(d.text.split())) for d in extracted)
            page_count = max(int(d.metadata.get("page_count") or 1) for d in extracted) if extracted else 0
            sample_meta = extracted[0].metadata if extracted else {}

            manifest_pages = int(mrow["pages"]) if mrow.get("pages") else page_count
            manifest_tables = int(mrow["tables_detected"]) if mrow.get("tables_detected") else len(table_parts)
            manifest_match = (
                page_count == manifest_pages and len(table_parts) == manifest_tables
            ) if mrow else True

            summary_rows.append(
                {
                    "corpus_group": tier_label,
                    "doc_id": mrow.get("doc_id") or sample_meta.get("doc_id") or "-",
                    "source": fpath.name,
                    "format": fpath.suffix.lower(),
                    "page_count": page_count,
                    "manifest_pages": manifest_pages,
                    "text_parts": len(text_parts),
                    "table_parts": len(table_parts),
                    "manifest_tables": manifest_tables,
                    "total_words": total_words,
                    "headings_count": len(all_headings),
                    "sample_headings": "; ".join(all_headings[:4]),
                    "department": sample_meta.get("department", ""),
                    "access_level": sample_meta.get("access_level", ""),
                    "manifest_match": manifest_match,
                    "status": "PASS" if total_words > 0 and page_count >= 1 and manifest_match else "FAIL",
                }
            )

            for part_idx, doc in enumerate(extracted):
                meta_clean = {k: v for k, v in doc.metadata.items() if k != "path"}
                all_jsonl_records.append(
                    {
                        "corpus_group": tier_label,
                        "doc_id": mrow.get("doc_id") or meta_clean.get("doc_id") or "-",
                        "source": fpath.name,
                        "part_index": part_idx,
                        "text": doc.text,
                        "metadata": meta_clean,
                    }
                )

    # ── Write JSONL & summary CSV ─────────────────────────────────────────────
    jsonl_path = OUT_DIR / "week02_extracted_corpus.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as fh:
        for rec in all_jsonl_records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    summary_csv_path = OUT_DIR / "week02_extraction_summary.csv"
    summary_fields = list(summary_rows[0].keys())
    with summary_csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=summary_fields)
        w.writeheader()
        w.writerows(summary_rows)

    # ── Manual / ground-truth spot-check comparison across 10 passages ────────
    spot_rows: list[dict] = []
    for spec in SPOT_CHECK_SPECS:
        fpath = SYN_DIR / spec["filename"]
        extracted = docs_by_name[spec["filename"]]
        orig_snip = _read_raw_ground_truth(fpath, spec["page"], spec["anchor_phrase"], spec["mode"])
        ext_snip, ext_full_text, ext_meta = _find_extracted_match(
            extracted, spec["page"], spec["anchor_phrase"], spec["mode"]
        )

        anchor_present = spec["anchor_phrase"].lower() in ext_snip.lower()
        retention = _token_retention_pct(orig_snip, ext_full_text)
        page_ok = int(ext_meta.get("page") or 0) == spec["page"]
        headings_captured = len(ext_meta.get("headings") or [])
        meta_ok = all(
            k in ext_meta
            for k in ("source", "file_type", "page", "page_count", "department", "access_level", "headings")
        )
        passed = anchor_present and retention >= 95.0 and page_ok and meta_ok

        spot_rows.append(
            {
                "sample_id": spec["sample_id"],
                "doc_id": spec["doc_id"],
                "filename": spec["filename"],
                "format": spec["format"],
                "page": spec["page"],
                "section": spec["section"],
                "anchor_phrase": spec["anchor_phrase"],
                "original_snippet": orig_snip,
                "extracted_snippet": ext_snip,
                "token_retention_pct": retention,
                "anchor_match": anchor_present,
                "page_ref_match": page_ok,
                "headings_captured": headings_captured,
                "metadata_complete": meta_ok,
                "status": "PASS" if passed else "FAIL",
            }
        )

    spot_csv_path = OUT_DIR / "week02_spot_check_comparison.csv"
    with spot_csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(spot_rows[0].keys()))
        w.writeheader()
        w.writerows(spot_rows)

    report = {
        "total_files_processed": len(summary_rows),
        "tier_a_files": sum(1 for r in summary_rows if r["corpus_group"] == "tier_a_synthetic"),
        "starter_sample_files": sum(1 for r in summary_rows if r["corpus_group"] == "starter_sample"),
        "total_extracted_parts": len(all_jsonl_records),
        "total_text_parts": sum(r["text_parts"] for r in summary_rows),
        "total_table_parts": sum(r["table_parts"] for r in summary_rows),
        "total_words_extracted": sum(r["total_words"] for r in summary_rows),
        "total_headings_tier_a": sum(
            r["headings_count"] for r in summary_rows if r["corpus_group"] == "tier_a_synthetic"
        ),
        "spot_checks_total": len(spot_rows),
        "spot_checks_passed": sum(1 for r in spot_rows if r["status"] == "PASS"),
        "mean_token_retention_pct": round(
            sum(r["token_retention_pct"] for r in spot_rows) / len(spot_rows), 2
        ),
        "all_passed": all(r["status"] == "PASS" for r in summary_rows)
        and all(r["status"] == "PASS" for r in spot_rows),
        "summary_rows": summary_rows,
        "spot_check_rows": spot_rows,
    }
    report_path = OUT_DIR / "week02_spot_check_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def main() -> int:
    report = run_extraction_and_validation()
    print("=" * 72)
    print("WEEK 02 EXTRACTION & SPOT-CHECK VALIDATION REPORT")
    print("=" * 72)
    print(f"Files processed         : {report['total_files_processed']} ({report['tier_a_files']} Tier A + {report['starter_sample_files']} Sample)")
    print(f"Extracted parts (JSONL) : {report['total_extracted_parts']} ({report['total_text_parts']} text + {report['total_table_parts']} table)")
    print(f"Total words extracted   : {report['total_words_extracted']}")
    print(f"Tier A headings captured: {report['total_headings_tier_a']}")
    print(f"Spot-check comparisons  : {report['spot_checks_passed']} / {report['spot_checks_total']} PASS")
    print(f"Mean token retention    : {report['mean_token_retention_pct']}%")
    print(f"STATUS                  : {'PASS' if report['all_passed'] else 'FAIL'}")
    print("=" * 72)
    for row in report["spot_check_rows"]:
        print(f"  [{row['status']}] {row['sample_id']} {row['doc_id']} ({row['format']}, p.{row['page']}): retention={row['token_retention_pct']}% anchor={row['anchor_match']} meta={row['metadata_complete']} headings={row['headings_captured']}")
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
