"""Unit and integrity tests for Week 03 chunking & retrieval recall comparison."""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from app.ingestion.chunking import chunk_documents
from app.ingestion.models import SourceDocument

REPO_ROOT = Path(__file__).resolve().parent.parent
CORPUS_JSONL = REPO_ROOT / "data" / "extracted" / "week02_extracted_corpus.jsonl"
EVIDENCE_JSON = REPO_ROOT / "data" / "eval" / "week03_labeled_evidence.json"
CHUNKING_DIR = REPO_ROOT / "data" / "chunking"
SUMMARY_CSV = CHUNKING_DIR / "week03_chunking_summary.csv"
PER_Q_CSV = CHUNKING_DIR / "week03_chunking_per_question.csv"
REPORT_JSON = CHUNKING_DIR / "week03_chunking_report.json"


def _norm_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _load_tier_a_docs() -> list[SourceDocument]:
    docs: list[SourceDocument] = []
    for line in CORPUS_JSONL.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("corpus_group") != "tier_a_synthetic":
            continue
        meta = dict(row["metadata"])
        meta["doc_id"] = row["doc_id"]
        meta["part_index"] = row["part_index"]
        docs.append(SourceDocument(text=row["text"], metadata=meta))
    return docs


def test_chunk_documents_supports_overrides_and_table_ablation():
    docs = _load_tier_a_docs()
    c_default = chunk_documents(docs)
    c_prod = chunk_documents(docs, chunk_size=900, chunk_overlap=150, keep_tables_intact=True)
    assert len(c_default) == len(c_prod) == 58

    c_tiny = chunk_documents(docs, chunk_size=300, chunk_overlap=0, keep_tables_intact=True)
    c_coarse = chunk_documents(docs, chunk_size=1800, chunk_overlap=0, keep_tables_intact=True)
    assert len(c_tiny) > len(c_prod) > len(c_coarse)

    c_split_tbl = chunk_documents(docs, chunk_size=900, chunk_overlap=150, keep_tables_intact=False)
    tbl_intact = sum(1 for c in c_prod if c.metadata.get("content_type") == "table")
    tbl_split = sum(1 for c in c_split_tbl if c.metadata.get("content_type") == "table")
    assert tbl_intact == 24
    assert tbl_split > tbl_intact


def test_all_labeled_evidence_passages_match_corpus_verbatim():
    docs = _load_tier_a_docs()
    by_doc: dict[str, list[SourceDocument]] = {}
    for d in docs:
        by_doc.setdefault(d.metadata["doc_id"], []).append(d)

    ev_data = json.loads(EVIDENCE_JSON.read_text(encoding="utf-8"))
    assert len(ev_data["questions"]) == 19

    total_ev = 0
    for q in ev_data["questions"]:
        assert q["evidence_passages"]
        for ev in q["evidence_passages"]:
            total_ev += 1
            candidates = [
                d
                for d in by_doc[ev["doc_id"]]
                if d.metadata.get("page") == ev["page"]
                and d.metadata.get("content_type") == ev["content_type"]
            ]
            target = _norm_ws(ev["passage"])
            assert any(target in _norm_ws(d.text) for d in candidates), (
                f"Evidence {ev['evidence_id']} missing verbatim in {ev['doc_id']} p.{ev['page']}"
            )
    assert total_ev == 34


def test_week03_benchmark_artifacts_and_empirical_trends():
    rep = json.loads(REPORT_JSON.read_text(encoding="utf-8"))
    assert rep["corpus_parts"] == 41
    assert rep["total_questions"] == 19
    assert rep["total_labeled_passages"] == 34
    assert rep["configs_tested"] == 8

    with SUMMARY_CSV.open("r", encoding="utf-8") as f:
        s_rows = list(csv.DictReader(f))
    with PER_Q_CSV.open("r", encoding="utf-8") as f:
        q_rows = list(csv.DictReader(f))

    assert len(s_rows) == 8 * 3  # 8 configs x 3 retrievers
    assert len(q_rows) == 8 * 3 * 19

    geom = {g["config_id"]: g for g in rep["config_geometry"]}
    assert geom["C1_300_o0"]["total_chunks"] > geom["C3_600_o100"]["total_chunks"] > geom["C5_900_o150"]["total_chunks"] > geom["C6_1200_o200"]["total_chunks"] > geom["C7_1800_o0"]["total_chunks"]
    assert geom["C5_900_o150"]["evidence_split_rate_pct"] == 0.0
    assert geom["C4_900_o0"]["evidence_split_rate_pct"] > 0.0

    hyb = {r["config_id"]: r for r in rep["summary_rows"] if r["retriever"] == "hybrid_rrf"}
    # Overlap at 900 chars improves Recall@3, Recall@5, and MRR
    assert hyb["C5_900_o150"]["passage_recall_at_3_pct"] > hyb["C4_900_o0"]["passage_recall_at_3_pct"]
    assert hyb["C5_900_o150"]["passage_recall_at_5_pct"] > hyb["C4_900_o0"]["passage_recall_at_5_pct"]
    assert hyb["C5_900_o150"]["mrr_passage"] > hyb["C4_900_o0"]["mrr_passage"]
    # Production 900/150 outperforms coarse 1800/0 on Context Precision@5 and Recall@3
    assert hyb["C5_900_o150"]["context_precision_at_5_pct"] > hyb["C7_1800_o0"]["context_precision_at_5_pct"]
    assert hyb["C5_900_o150"]["passage_recall_at_3_pct"] > hyb["C7_1800_o0"]["passage_recall_at_3_pct"]
    # Intact tables preserve higher MRR than splitting tables at 900/150
    assert hyb["C5_900_o150"]["mrr_passage"] > hyb["C8_900_o150_split_tbl"]["mrr_passage"]
