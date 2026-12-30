"""
Week 02 Verification Tests: Format-Specific Extraction, Headings Preservation,
Page References, Metadata Completeness, and Spot-Check Passage Fidelity.
"""
from __future__ import annotations

from pathlib import Path

from app.ingestion.loaders import load_document


SYN_DIR = Path("data/permitted_corpus/synthetic_controlled")


class TestWeek02FormatExtraction:
    def test_pdf_preserves_headings_pages_tables_and_metadata(self):
        docs = load_document(SYN_DIR / "INT_Employee_Handbook_v2.0.pdf")
        text_parts = [d for d in docs if d.metadata.get("content_type") == "text"]
        table_parts = [d for d in docs if d.metadata.get("content_type") == "table"]

        assert len(text_parts) == 3
        assert len(table_parts) >= 3
        assert all(d.metadata["page_count"] == 3 for d in docs)
        assert {d.metadata["page"] for d in text_parts} == {1, 2, 3}

        p1_headings = text_parts[0].metadata["headings"]
        assert any("Employee Handbook" in h for h in p1_headings)
        assert "#" in text_parts[0].text
        assert all("word_count" in d.metadata and d.metadata["word_count"] > 0 for d in docs)
        assert all(d.metadata["department"] == "all_employees" for d in docs)
        assert all(d.metadata["access_level"] == "internal" for d in docs)

    def test_docx_preserves_title_headings_tables_and_page_meta(self):
        docs = load_document(SYN_DIR / "HR_Performance_Appraisal_Guide_v2.2.docx")
        text_parts = [d for d in docs if d.metadata.get("content_type") == "text"]
        table_parts = [d for d in docs if d.metadata.get("content_type") == "table"]

        assert len(text_parts) == 1
        assert len(table_parts) == 2
        meta = text_parts[0].metadata
        assert meta["page"] == 1
        assert meta["page_count"] == 1
        assert meta["table_count"] == 2
        assert len(meta["headings"]) >= 4
        assert any("Performance Appraisal" in h for h in meta["headings"])
        assert meta["department"] == "hr"
        assert meta["access_level"] == "confidential"
        assert "55%" in table_parts[1].text

    def test_markdown_extracts_frontmatter_and_headings_without_rbac_override(self):
        docs = load_document(SYN_DIR / "ENG_API_Deployment_Runbook_v3.1.md")
        assert len(docs) == 1
        meta = docs[0].metadata
        assert meta["doc_id"] == "DOC-007"
        assert meta["version"] == "3.1"
        assert meta["owner"] == "Siddharth Rao"
        assert meta["effective_date"] == "2026-06-01"
        assert meta["page"] == 1
        assert meta["page_count"] == 1
        assert len(meta["headings"]) >= 5
        # RBAC tags remain strictly filename-prefix governed
        assert meta["department"] == "all_employees"
        assert meta["access_level"] == "internal"

        # Markdown pipe table in DOC-002 splits into an atomic table chunk with zero duplication
        faq_docs = load_document(SYN_DIR / "PUB_Customer_Support_FAQ_v1.2.md")
        faq_tables = [d for d in faq_docs if d.metadata["content_type"] == "table"]
        faq_text = [d for d in faq_docs if d.metadata["content_type"] == "text"]
        assert len(faq_tables) == 1
        assert len(faq_text) == 1
        assert "P1 - Critical" in faq_tables[0].text
        assert "P1 - Critical" not in faq_text[0].text
        assert faq_tables[0].metadata["headings"] == [
            "Priority",
            "Description",
            "Initial Response (Business Tier)",
            "Resolution Target",
        ]

    def test_txt_extracts_header_metadata_and_numbered_section_headings(self):
        docs = load_document(SYN_DIR / "INT_Remote_Work_Equipment_Policy_v1.1.txt")
        assert len(docs) == 1
        meta = docs[0].metadata
        assert meta["doc_id"] == "DOC-006"
        assert meta["version"] == "1.1"
        assert meta["owner"] == "Karan Joshi"
        assert meta["page"] == 1
        assert meta["page_count"] == 1
        assert "1. ELIGIBILITY" in meta["headings"]
        assert "2. STIPEND AMOUNT & APPROVED ITEMS" in meta["headings"]
        assert meta["department"] == "all_employees"
        assert meta["access_level"] == "internal"

    def test_csv_preserves_headers_row_count_and_markdown_table(self):
        docs = load_document(SYN_DIR / "ENG_Model_Release_Checklist_v1.0.csv")
        assert len(docs) == 1
        meta = docs[0].metadata
        assert meta["content_type"] == "table"
        assert meta["page"] == 1
        assert meta["page_count"] == 1
        assert meta["row_count"] == 18
        assert meta["column_count"] == 6
        assert meta["word_count"] == 297  # excludes '|' and '---' delimiter tokens
        assert "gate_id" in meta["headings"]
        assert "GATE-11" in docs[0].text

    def test_end_to_end_extraction_pipeline_and_spot_checks_pass(self):
        from scripts.extract_and_validate_week02 import run_extraction_and_validation

        report = run_extraction_and_validation()
        assert report["tier_a_files"] == 12
        assert report["starter_sample_files"] == 6
        assert report["spot_checks_total"] == 12
        assert report["spot_checks_passed"] == 12
        assert report["mean_token_retention_pct"] >= 95.0
        assert all(
            r["manifest_match"]
            for r in report["summary_rows"]
            if r["corpus_group"] == "tier_a_synthetic"
        )
        assert report["all_passed"] is True
