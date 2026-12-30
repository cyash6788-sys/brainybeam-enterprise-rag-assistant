"""
Unit and integration tests covering Milestones 1-8.
All tests run offline without external API keys or a live PostgreSQL server.
"""
from __future__ import annotations

import base64
import csv
import io
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import docx
import pytest
import yaml
from fastapi.testclient import TestClient
from langchain_core.documents import Document


REPO_ROOT = Path(__file__).parent.parent


# ── Milestone 1: Config & Environment ─────────────────────────────────────────

class TestMilestone1Config:
    def test_default_settings_match_spec(self, monkeypatch):
        monkeypatch.delenv("EMBEDDING_PROVIDER", raising=False)
        monkeypatch.delenv("EMBEDDING_DIMENSIONS", raising=False)
        monkeypatch.delenv("AGENT_MAX_STEPS", raising=False)
        from app.config import Settings

        s = Settings(_env_file=None)
        assert s.app_name == "Enterprise Intelligent Knowledge Assistant"
        assert s.embedding_provider == "huggingface"
        assert s.hf_embedding_model == "sentence-transformers/all-MiniLM-L6-v2"
        assert s.embedding_dimensions == 384
        assert s.agent_max_steps == 4

    def test_assert_production_ready_allows_local_hf_and_ollama(self):
        from app.config import Settings

        s = Settings(
            _env_file=None,
            app_env="production",
            jwt_secret="x" * 32,
            embedding_provider="huggingface",
            openai_base_url="http://localhost:11434/v1",
            openai_api_key="",
        )
        s.assert_production_ready()  # should not raise

    def test_assert_production_ready_requires_key_for_openai_embeddings(self):
        from app.config import Settings

        s = Settings(
            _env_file=None,
            app_env="production",
            jwt_secret="x" * 32,
            embedding_provider="openai",
            openai_base_url="http://localhost:11434/v1",
            openai_api_key="",
        )
        with pytest.raises(ValueError, match="OPENAI_API_KEY"):
            s.assert_production_ready()

    def test_assert_production_ready_requires_key_for_openai_llm(self):
        from app.config import Settings

        s = Settings(
            _env_file=None,
            app_env="production",
            jwt_secret="x" * 32,
            embedding_provider="huggingface",
            openai_base_url="",
            openai_api_key="",
        )
        with pytest.raises(ValueError, match="OPENAI_API_KEY"):
            s.assert_production_ready()


# ── Milestone 2: PyMuPDF & DOCX Metadata Loaders ──────────────────────────────

class TestMilestone2Loaders:
    def test_load_pdf_extracts_text_tables_and_metadata(self):
        from app.ingestion.chunking import chunk_documents
        from app.ingestion.loaders import load_document

        pdf_path = REPO_ROOT / "data" / "sample_docs" / "hr_benefits_table.pdf"
        docs = load_document(pdf_path)

        assert len(docs) >= 2
        table_docs = [d for d in docs if d.metadata.get("content_type") == "table"]
        text_docs = [d for d in docs if d.metadata.get("content_type") == "text"]
        assert table_docs, "Expected at least one extracted markdown table"
        assert text_docs, "Expected non-empty page text"

        assert "| Role |" in table_docs[0].text
        assert "Full-time" in table_docs[0].text
        assert "HR Benefits Overview" in text_docs[0].text

        for d in docs:
            assert d.metadata["file_type"] == "pdf"
            assert d.metadata["page"] == 1
            assert d.metadata["page_count"] == 1
            assert "title" in d.metadata
            assert "author" in d.metadata
            assert "subject" in d.metadata
            assert "creation_date" in d.metadata
            assert d.metadata["department"] == "hr"
            assert d.metadata["access_level"] == "confidential"

        # Table chunk must stay intact after chunking
        chunks = chunk_documents(docs)
        table_chunks = [c for c in chunks if c.metadata.get("content_type") == "table"]
        assert len(table_chunks) == len(table_docs)
        assert "| Full-time | 20 | 10 | 3 | Full |" in table_chunks[0].text

    def test_load_docx_extracts_core_properties_and_tables(self):
        from app.ingestion.loaders import load_document

        docx_path = REPO_ROOT / "data" / "sample_docs" / "security_policy_v2.docx"
        docs = load_document(docx_path)

        assert len(docs) >= 2
        text_docs = [d for d in docs if d.metadata.get("content_type") == "text"]
        table_docs = [d for d in docs if d.metadata.get("content_type") == "table"]
        assert text_docs and table_docs
        assert "Security Policy" in text_docs[0].text
        assert "| Requirement |" in table_docs[0].text

        for d in docs:
            assert d.metadata["file_type"] == "docx"
            assert "title" in d.metadata
            assert "author" in d.metadata
            assert d.metadata["paragraph_count"] > 0
            assert d.metadata["department"] == "security"
            assert d.metadata["access_level"] == "restricted"


# ── Milestone 3: HuggingFace Embeddings Selection ─────────────────────────────

class TestMilestone3Embeddings:
    def test_get_embeddings_uses_huggingface_without_openai_key(self, monkeypatch):
        from app.config import get_settings
        import app.llm as llm_mod

        monkeypatch.setenv("EMBEDDING_PROVIDER", "huggingface")
        monkeypatch.setenv("OPENAI_API_KEY", "")
        get_settings.cache_clear()
        llm_mod._get_hf_embeddings.cache_clear()

        fake_hf = MagicMock()
        fake_hf.embed_query.return_value = [0.1] * 384

        with patch("app.llm._get_hf_embeddings", return_value=fake_hf) as mock_helper:
            emb = llm_mod.get_embeddings()
            vec = llm_mod.embed_query("test")

        mock_helper.assert_called_with("sentence-transformers/all-MiniLM-L6-v2")
        assert mock_helper.call_count == 2
        assert emb is fake_hf
        assert len(vec) == 384
        get_settings.cache_clear()


# ── Milestone 4: Bounded Agent Workflows & FastAPI Routes ─────────────────────

class TestMilestone4AgentWorkflows:
    def _base_state(self, **overrides):
        state = {
            "question": "Summarize HR policy",
            "active_question": "Summarize HR policy",
            "top_k": 4,
            "search_mode": "auto",
            "access_filter": None,
            "conversation_history": [],
            "preloaded_matches": None,
            "attempts": 0,
            "results": [],
            "answer": "",
            "sources": [],
            "needs_rewrite": False,
            "grounded": False,
            "workflow_steps": [],
        }
        state.update(overrides)
        return state

    @pytest.mark.parametrize("task_type", ["qa", "summarize", "compare", "draft_report"])
    def test_route_intent_dispatches_valid_task_types(self, task_type):
        from app.graph.nodes import route_by_intent, route_intent

        state = self._base_state(task_type=task_type)
        out = route_intent(state)
        assert out["task_type"] == task_type
        assert out["step_count"] == 0
        assert out["max_steps"] == 4
        assert route_by_intent(out) == task_type
        assert any(f"task_type={task_type}" in s for s in out["workflow_steps"])

    def test_route_intent_rejects_invalid_task_type(self):
        from app.graph.nodes import route_intent

        with pytest.raises(ValueError, match="Unsupported task_type"):
            route_intent(self._base_state(task_type="invalid_task"))

    def test_max_steps_bounds_rewrite_loop(self):
        from app.graph.nodes import grade_context, route_after_grade, route_intent

        state = route_intent(self._base_state(task_type="qa", max_steps=2))
        state["step_count"] = 1
        state["results"] = []
        graded = grade_context(state)
        assert graded["needs_rewrite"] is False
        assert route_after_grade(graded) == "generate"

    def test_compare_requires_at_least_two_documents(self):
        from app.graph.nodes import compare_documents, route_intent

        state = route_intent(
            self._base_state(task_type="compare", selected_sources=["only_one.pdf"])
        )
        with pytest.raises(ValueError, match="at least 2"):
            compare_documents(state)

    def test_run_agent_workflow_summarize_compare_and_draft_report_docx(self, monkeypatch):
        from app.config import get_settings
        from app.graph.workflow import run_agent_workflow

        monkeypatch.setenv("OPENAI_API_KEY", "sk-test-dummy")
        get_settings.cache_clear()

        matches = [
            (
                Document(
                    page_content="Full-time employees get 20 PTO days.",
                    metadata={"source": "hr_policy.md", "page": 1, "chunk_index": 0},
                ),
                0.95,
            ),
            (
                Document(
                    page_content="Passwords must be at least 12 characters.",
                    metadata={"source": "security_policy.md", "page": 1, "chunk_index": 0},
                ),
                0.92,
            ),
        ]

        fake_llm = MagicMock()
        fake_llm.invoke.side_effect = [
            SimpleNamespace(
                content="## Executive Summary\nHR policy grants 20 PTO days [hr_policy.md, p.1]."
            ),
            SimpleNamespace(
                content="| Dimension | hr_policy.md | security_policy.md | Classification |\n| --- | --- | --- | --- |\n| Focus | PTO [hr_policy.md, p.1] | Passwords [security_policy.md, p.1] | Difference |"
            ),
            SimpleNamespace(
                content="# Policy Report\n\n## Executive Summary\nSummary text [hr_policy.md, p.1].\n\n## Key Findings\n- Finding [security_policy.md, p.1]\n\n## Comparison / Analysis\nAnalysis.\n\n## Traceable Citations\n- hr_policy.md\n- security_policy.md"
            ),
        ]

        with patch("app.graph.nodes._chat_model", return_value=fake_llm):
            res_sum = run_agent_workflow(
                task_type="summarize",
                selected_sources=["hr_policy.md"],
                preloaded_matches=matches[:1],
            )
            assert res_sum.grounded is True
            assert "hr_policy.md" in res_sum.answer
            assert res_sum.citations[0].source == "hr_policy.md"

            res_cmp = run_agent_workflow(
                task_type="compare",
                selected_sources=["hr_policy.md", "security_policy.md"],
                preloaded_matches=matches,
            )
            assert res_cmp.grounded is True
            assert "security_policy.md" in res_cmp.answer

            res_rep = run_agent_workflow(
                task_type="draft_report",
                selected_sources=["hr_policy.md", "security_policy.md"],
                report_title="Policy Report",
                export_docx=True,
                preloaded_matches=matches,
            )
            assert res_rep.grounded is True
            assert res_rep.structured_output is not None
            assert res_rep.structured_output["title"] == "Policy Report"
            assert res_rep.docx_base64 is not None
            raw_docx = base64.b64decode(res_rep.docx_base64)
            parsed_doc = docx.Document(io.BytesIO(raw_docx))
            full_doc_text = "\n".join(p.text for p in parsed_doc.paragraphs)
            assert "Policy Report" in full_doc_text
            assert "Executive Summary" in full_doc_text

        get_settings.cache_clear()

    def test_new_agent_endpoints_in_openapi_and_auth_protected(self):
        from app.auth.jwt import TokenClaims
        from app.auth.rate_limit import require_rate_limit
        from app.main import app
        from app.retrieval.models import AgentWorkflowResponse, Source

        client = TestClient(app, raise_server_exceptions=False)

        # OpenAPI & Swagger UI contain all three routes
        spec = client.get("/openapi.json").json()
        assert "/documents/summarize" in spec["paths"]
        assert "/documents/compare" in spec["paths"]
        assert "/documents/draft-report" in spec["paths"]
        assert "/feedback" in spec["paths"]
        assert client.get("/docs").status_code == 200

        # /health returns {"status": "ok", "db": "ok"} when DB responds
        mock_conn = MagicMock()
        mock_conn.__enter__.return_value = mock_conn
        mock_conn.__exit__.return_value = False
        with patch("app.db.get_conn", return_value=mock_conn):
            health_resp = client.get("/health")
            assert health_resp.status_code == 200
            assert health_resp.json()["status"] == "ok"
            assert health_resp.json()["db"] == "ok"

        # Unauthenticated calls return 401
        assert client.post("/documents/summarize", json={"sources": ["a.md"]}).status_code == 401
        assert client.post("/documents/compare", json={"sources": ["a.md", "b.md"]}).status_code == 401
        assert client.post(
            "/documents/draft-report", json={"sources": ["a.md"], "title": "T"}
        ).status_code == 401

        fake_claims = TokenClaims(
            subject="tester", domain="all", max_access_level=3, raw_actions=["read:restricted"]
        )
        app.dependency_overrides[require_rate_limit] = lambda: fake_claims
        try:
            mock_resp = AgentWorkflowResponse(
                task_type="summarize",
                answer="Summary [a.md]",
                citations=[Source(source="a.md", page=1)],
                sources=[Source(source="a.md", page=1)],
                grounded=True,
                workflow_steps=["routed intent: task_type=summarize"],
            )
            with patch("app.main.run_agent_workflow", return_value=mock_resp):
                r = client.post("/documents/summarize", json={"sources": ["a.md"]})
                assert r.status_code == 200
                body = r.json()
                assert body["grounded"] is True
                assert body["workflow_steps"] == ["routed intent: task_type=summarize"]

                r_cmp = client.post(
                    "/documents/compare",
                    json={"sources": ["a.md", "b.md"], "aspect": "security"},
                )
                assert r_cmp.status_code == 200

                r_rep = client.post(
                    "/documents/draft-report",
                    json={"sources": ["a.md"], "title": "Report", "export_docx": True},
                )
                assert r_rep.status_code == 200
        finally:
            app.dependency_overrides.clear()


# ── Milestone 5: Streamlit App Smoke Test ─────────────────────────────────────

class TestMilestone5StreamlitUI:
    def test_streamlit_app_renders_5_tabs_without_errors(self):
        from streamlit.testing.v1 import AppTest

        fake_resp = MagicMock(ok=False, status_code=503)
        fake_resp.json.return_value = {}

        with patch("requests.get", return_value=fake_resp):
            at = AppTest.from_file(str(REPO_ROOT / "streamlit_app.py"), default_timeout=20)
            at.run()

        assert not at.exception
        tab_labels = [t.label for t in at.tabs]
        assert tab_labels == [
            "Upload Documents",
            "Document Library",
            "Ask Questions",
            "Summarize, Compare & Report",
            "Settings & Debug",
        ]


# ── Milestone 6: RAGAS Evaluation Metrics, Sweep & CSV Export ─────────────────

class TestMilestone6Evaluation:
    def test_compute_unsupported_claim_rate(self):
        from app.evaluation.runner import QuestionResult, compute_unsupported_claim_rate

        rows = [
            QuestionResult("q1", "a1", ["c1"], "gt1", 100.0, grounded=True, faithfulness=0.9),
            QuestionResult("q2", "a2", ["c2"], "gt2", 100.0, grounded=False, faithfulness=0.95),
            QuestionResult("q3", "a3", ["c3"], "gt3", 100.0, grounded=True, faithfulness=0.6),
            QuestionResult("q4", "a4", ["c4"], "gt4", 100.0, grounded=True, faithfulness=0.7),
        ]
        # q2 (grounded=False) and q3 (faithfulness=0.6 < 0.7) are flagged -> 2/4 = 50.0%
        assert compute_unsupported_claim_rate(rows) == 50.0
        assert compute_unsupported_claim_rate([]) == 0.0

    def test_export_results_csv_and_sweep_configs(self, tmp_path):
        from app.evaluation.runner import EvalResult, QuestionResult
        from tests.run_evaluation import build_sweep_configs, export_results_csv, parse_top_k_values

        assert parse_top_k_values(None, sweep=True) == [3, 5, 8]
        assert parse_top_k_values("3, 5, 8", sweep=True) == [3, 5, 8]
        assert parse_top_k_values(None, sweep=False) == [4]

        configs = build_sweep_configs([3, 5])
        assert len(configs) == 6
        assert {c["config_label"] for c in configs} == {
            "semantic_k3",
            "hybrid_norerank_k3",
            "hybrid_rerank_k3",
            "semantic_k5",
            "hybrid_norerank_k5",
            "hybrid_rerank_k5",
        }

        er = EvalResult(
            search_mode="hybrid",
            top_k=4,
            config_label="hybrid_rerank_k4",
            chunk_size=900,
            reranker_enabled=True,
            context_precision=0.9,
            context_recall=0.85,
            faithfulness=0.92,
            answer_relevancy=0.88,
            unsupported_claim_rate=0.0,
            mean_latency_ms=320.5,
            rows=[
                QuestionResult(
                    question="What is PTO?",
                    answer="20 days [hr_policy.md]",
                    contexts=["Full-time employees receive 20 PTO days."],
                    ground_truth="20 days",
                    latency_ms=320.5,
                    grounded=True,
                    context_precision=0.9,
                    context_recall=0.85,
                    faithfulness=0.92,
                    answer_relevancy=0.88,
                )
            ],
        )

        csv_out = tmp_path / "eval_results.csv"
        export_results_csv([er], out_path=csv_out)
        assert csv_out.exists()

        with csv_out.open("r", encoding="utf-8") as fh:
            written = list(csv.DictReader(fh))
        assert len(written) == 2
        assert written[0]["record_type"] == "aggregate"
        assert written[0]["config_label"] == "hybrid_rerank_k4"
        assert written[1]["record_type"] == "question"
        assert written[1]["question"] == "What is PTO?"

    def test_run_evaluation_cli_help_flags(self):
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "tests" / "run_evaluation.py"), "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0
        assert "--mode" in proc.stdout
        assert "--sweep" in proc.stdout
        assert "--top-k" in proc.stdout


# ── Milestone 7 & 8: Docker, Notebooks & Power BI Docs ────────────────────────

class TestMilestone7And8Artifacts:
    def test_dockerfile_and_compose_structure(self):
        dockerfile = (REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")
        assert "FROM python:3.11-slim" in dockerfile
        assert "8000" in dockerfile and "8501" in dockerfile

        compose = yaml.safe_load(
            (REPO_ROOT / "docker-compose.pgvector.yml").read_text(encoding="utf-8")
        )
        services = compose["services"]
        assert set(services.keys()) == {"postgres", "app", "streamlit"}
        assert services["streamlit"]["environment"]["API_BASE"] == "http://app:8000"
        assert "8501:8501" in services["streamlit"]["ports"]

    def test_notebooks_and_powerbi_guide_valid(self):
        for nb_name in [
            "01_document_chunk_eda.ipynb",
            "02_ragas_benchmark_analysis.ipynb",
        ]:
            nb = json.loads((REPO_ROOT / "notebooks" / nb_name).read_text(encoding="utf-8"))
            assert nb["nbformat"] == 4
            assert len(nb["cells"]) >= 4

        pbi = (REPO_ROOT / "powerbi" / "README.md").read_text(encoding="utf-8")
        for token in ("localhost:5433", "eval_runs", "user_feedback", "documents", "eval_results.csv"):
            assert token in pbi
