"""
Verification tests for Permitted Corpus Inventory, Supported Formats,
Representative Question Set, and Unauthorized Content Exclusion.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path

import jose.jwt as jose_jwt
import pytest
from fastapi.testclient import TestClient

from app.access.rbac import ROLE_POLICIES
from app.auth.jwt import claims_to_access_filter, decode_token
from app.config import get_settings
from app.graph.nodes import check_grounding, generate_answer
from app.ingestion.inventory import (
    build_live_inventory,
    build_pack_inventory,
    filter_authorized_documents,
    load_boundary_policy,
    load_corpus_inventory,
    load_exclusion_log,
    resolve_permitted_roles,
    scan_forbidden_content,
    validate_upload_boundary,
)
from app.ingestion.loaders import SUPPORTED_EXTENSIONS, load_document
from app.retrieval.vector_store import _build_pgvector_where


def _mint_test_token(sub: str, domain: str, actions: list[str]) -> str:
    settings = get_settings()
    return jose_jwt.encode(
        {
            "sub": sub,
            "domain": domain,
            "actions": actions,
            "exp": datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=1),
        },
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


class TestPermittedCorpusInventory:
    def test_inventory_matches_disk_files_with_owner_format_version_scope(self):
        spec = load_corpus_inventory("data/corpus_inventory.json")
        live = build_live_inventory("data/sample_docs", "data/corpus_inventory.json")
        disk_files = sorted(
            p.name for p in Path("data/sample_docs").iterdir() if p.is_file()
        )

        assert [item["source"] for item in live] == disk_files
        assert len(live) == 6
        declared_by_src = {d["source"]: d for d in spec["permitted_documents"]}
        assert set(declared_by_src) == set(disk_files)

        for record in live:
            declared = declared_by_src[record["source"]]
            assert record["owner"] == declared["owner"] and record["owner"] != "Unassigned"
            assert record["format"] == declared["format"]
            assert record["version"] == declared["version"]
            assert record["department"] == declared["department"]
            assert record["access_level"] == declared["access_level"]
            assert record["sha256_prefix"] == declared["sha256_prefix"]
            assert record["size_bytes"] == declared["size_bytes"]
            assert record["extracted_docs_count"] >= 1
            assert set(record["permitted_roles"]) == set(
                resolve_permitted_roles(record["department"], record["access_level"])
            )

    def test_supported_formats_and_boundary_validation(self):
        assert SUPPORTED_EXTENSIONS == {".txt", ".md", ".pdf", ".docx", ".csv"}

        ok_pdf, _ = validate_upload_boundary("policy.pdf", "application/pdf", 1024)
        ok_docx, _ = validate_upload_boundary(
            "handbook.docx",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            2048,
        )
        ok_md, _ = validate_upload_boundary("notes.md", "text/markdown", 512)
        ok_txt, _ = validate_upload_boundary("readme.txt", "text/plain", 256)
        ok_csv, _ = validate_upload_boundary("checklist.csv", "text/csv", 2048)
        assert all([ok_pdf, ok_docx, ok_md, ok_txt, ok_csv])

        for bad_name in (
            "payload.exe",
            "salaries.xlsx",
            "legacy.doc",
            "deck.pptx",
            "prod.env",
            "diagram.png",
            "archive.zip",
        ):
            valid, reason = validate_upload_boundary(bad_name, "application/octet-stream", 100)
            assert valid is False
            assert "Unsupported document format" in reason

        oversized_ok, oversized_reason = validate_upload_boundary(
            "huge.pdf",
            "application/pdf",
            51 * 1024 * 1024,
            policy_path="data/manifest/access_boundary_policy.json",
        )
        assert oversized_ok is False
        assert "50 MB limit" in oversized_reason

        bad_mime_ok, bad_mime_reason = validate_upload_boundary(
            "spoofed.pdf", "application/x-msdownload", 100
        )
        assert bad_mime_ok is False
        assert "Unsupported MIME type" in bad_mime_reason

    def test_permitted_corpus_pack_manifest_loader_and_zero_secrets(self):
        records = build_pack_inventory()
        assert len(records) == 20
        synthetic = [r for r in records if r["source_type"] == "Controlled Synthetic"]
        public_ref = [r for r in records if r["source_type"] == "Real Public Reference"]
        assert len(synthetic) == 12
        assert len(public_ref) == 8

        for rec in synthetic:
            assert rec["local_exists"] is True
            assert rec["sha256"] == rec["manifest_sha256"]
            assert rec["extracted_docs_count"] >= 1
            assert rec["forbidden_hits"] == []

        for pub in public_ref:
            assert pub["source_url"].startswith("https://")
            assert pub["license"]

        # Controlled CSV checklist parses cleanly as an intact markdown table chunk
        csv_docs = load_document(
            "data/permitted_corpus/synthetic_controlled/ENG_Model_Release_Checklist_v1.0.csv"
        )
        assert len(csv_docs) == 1
        assert csv_docs[0].metadata["content_type"] == "table"
        assert csv_docs[0].metadata["department"] == "all_employees"
        assert csv_docs[0].metadata["access_level"] == "internal"
        assert "GATE-11" in csv_docs[0].text

    def test_exclusion_log_and_secret_pii_regex_gates(self):
        exclusions = load_exclusion_log()
        policy = load_boundary_policy()
        golden = json.loads(Path("data/eval/golden_questions.json").read_text(encoding="utf-8"))

        assert len(exclusions) == 10
        assert len(golden["questions"]) == 45
        assert {q["question_id"] for q in golden["questions"]} == {f"Q{i:02d}" for i in range(1, 46)}
        assert set(policy["role_access_matrix"].keys()) == {
            "guest",
            "employee",
            "hr_staff",
            "finance_team",
            "manager",
            "security_team",
            "admin",
        }

        # Synthetic negative checks for Secret / Indian PII regex gates
        assert "openai_or_sk_key" in scan_forbidden_content("OPENAI_API_KEY=sk-1234567890abcdefghijklmnop")
        assert "pan_india" in scan_forbidden_content("Employee PAN: ABCDE1234F")
        assert "aadhaar_india" in scan_forbidden_content("Aadhaar: 2345 6789 0123")
        assert "private_key_header" in scan_forbidden_content("-----BEGIN RSA PRIVATE KEY-----")

    def test_upload_endpoint_rejects_disallowed_format_with_415(self):
        from app.main import app

        token = _mint_test_token("admin-1", "all", ["read:restricted"])
        client = TestClient(app)
        resp = client.post(
            "/documents/upload",
            files={"file": ("secrets.xlsx", b"dummy", "application/vnd.ms-excel")},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 415


class TestAccessBoundariesAndExcludedContent:
    @pytest.mark.parametrize(
        "role,expected_allowed,expected_excluded",
        [
            (
                "employee",
                {"product_faq.md"},
                {
                    "hr_benefits_table.pdf",
                    "hr_policy.md",
                    "incident_response.md",
                    "security_policy.md",
                    "security_policy_v2.docx",
                },
            ),
            (
                "anonymous",
                {"product_faq.md"},
                {
                    "hr_benefits_table.pdf",
                    "hr_policy.md",
                    "incident_response.md",
                    "security_policy.md",
                    "security_policy_v2.docx",
                },
            ),
            (
                "hr_manager",
                {"hr_benefits_table.pdf", "hr_policy.md", "product_faq.md"},
                {"incident_response.md", "security_policy.md", "security_policy_v2.docx"},
            ),
            (
                "support_agent",
                {"product_faq.md"},
                {
                    "hr_benefits_table.pdf",
                    "hr_policy.md",
                    "incident_response.md",
                    "security_policy.md",
                    "security_policy_v2.docx",
                },
            ),
            (
                "hr_staff",
                set(),
                {
                    "hr_benefits_table.pdf",
                    "hr_policy.md",
                    "incident_response.md",
                    "product_faq.md",
                    "security_policy.md",
                    "security_policy_v2.docx",
                },
            ),
            (
                "security_engineer",
                {
                    "hr_benefits_table.pdf",
                    "hr_policy.md",
                    "incident_response.md",
                    "product_faq.md",
                    "security_policy.md",
                    "security_policy_v2.docx",
                },
                set(),
            ),
            (
                "admin",
                {
                    "hr_benefits_table.pdf",
                    "hr_policy.md",
                    "incident_response.md",
                    "product_faq.md",
                    "security_policy.md",
                    "security_policy_v2.docx",
                },
                set(),
            ),
        ],
    )
    def test_role_based_document_inclusion_and_exclusion(
        self, role, expected_allowed, expected_excluded
    ):
        assert role in ROLE_POLICIES
        live = build_live_inventory("data/sample_docs", "data/corpus_inventory.json")
        allowed, excluded = filter_authorized_documents(live, role)
        assert {d["source"] for d in allowed} == expected_allowed
        assert {d["source"] for d in excluded} == expected_excluded

    def test_jwt_and_department_sql_where_clauses_exclude_unauthorized_chunks(self):
        from app.retrieval.models import AccessFilter

        # JWT token with read:public excludes confidential & restricted levels in SQL
        token = _mint_test_token("emp-1", "product", ["read:public"])
        claims = decode_token(token)
        jwt_filter = claims_to_access_filter(claims)

        jwt_sql, jwt_params = _build_pgvector_where(jwt_filter)
        assert "(metadata_json->>'access_level') = ANY" in jwt_sql
        assert jwt_params == (["public"],)

        # Department-scoped AccessFilter enforces BOTH department and access_level in SQL
        support_policy = ROLE_POLICIES["support_agent"]
        dept_filter = AccessFilter(
            departments=sorted(support_policy.departments),
            max_access_level=support_policy.max_access_level,
        )
        dept_sql, dept_params = _build_pgvector_where(dept_filter)
        assert "metadata_json->>'department' = ANY" in dept_sql
        assert "(metadata_json->>'access_level') = ANY" in dept_sql
        assert dept_params == (["product"], ["public", "internal"])

    def test_representative_questions_and_out_of_corpus_refusal(self):
        spec = load_corpus_inventory("data/corpus_inventory.json")
        eval_items = json.loads(Path("tests/eval_dataset.json").read_text(encoding="utf-8"))

        # Verify eval_dataset spans all three enterprise domains and access tiers
        assert {item["domain"] for item in eval_items} == {"hr", "security", "support"}
        assert len(spec["representative_questions"]["authorized_queries"]) >= 5
        assert len(spec["representative_questions"]["excluded_or_unauthorized_queries"]) >= 5

        # Out-of-corpus / unauthorized query with empty retrieval never hallucinates
        state = generate_answer(
            {
                "question": "What is the CEO's personal bank account number?",
                "active_question": "What is the CEO's personal bank account number?",
                "task_type": "qa",
                "results": [],
                "attempts": 0,
                "step_count": 1,
                "max_steps": 4,
                "workflow_steps": [],
            }
        )
        assert "do not know" in state["answer"].lower()
        assert state["sources"] == []

        checked = check_grounding(state)
        assert checked["grounded"] is False
