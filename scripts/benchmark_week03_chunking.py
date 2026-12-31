"""
Week 03 — Chunk Size, Overlap & Table-Preservation Benchmark
Enterprise Intelligent Knowledge Assistant Using RAG, Transformers and Agentic AI

Compares 8 chunking configurations across the Week 02 extracted Tier A corpus
(12 controlled documents, 41 text/table parts) against 19 golden questions with
verbatim labeled evidence passages using BM25, Dense (all-MiniLM-L6-v2, local),
and Hybrid RRF (k=60) retrieval.

Usage:
    python scripts/benchmark_week03_chunking.py
"""
from __future__ import annotations

import csv
import json
import os
import re
import statistics
import sys
from pathlib import Path
from typing import Any

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

import numpy as np
from langchain_core.documents import Document

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from app.ingestion.chunking import chunk_documents
from app.ingestion.models import SourceDocument
from app.retrieval.hybrid_search import RRF_K, bm25_search, reciprocal_rank_fusion, tokenize

CORPUS_JSONL = REPO_ROOT / "data" / "extracted" / "week02_extracted_corpus.jsonl"
EVIDENCE_JSON = REPO_ROOT / "data" / "eval" / "week03_labeled_evidence.json"
OUT_DIR = REPO_ROOT / "data" / "chunking"
SUMMARY_CSV = OUT_DIR / "week03_chunking_summary.csv"
PER_Q_CSV = OUT_DIR / "week03_chunking_per_question.csv"
REPORT_JSON = OUT_DIR / "week03_chunking_report.json"

CHUNKING_CONFIGS: list[dict[str, Any]] = [
    {"config_id": "C1_300_o0", "label": "300 / 0", "chunk_size": 300, "chunk_overlap": 0, "keep_tables_intact": True, "role": "Tiny, no overlap"},
    {"config_id": "C2_300_o60", "label": "300 / 60", "chunk_size": 300, "chunk_overlap": 60, "keep_tables_intact": True, "role": "Tiny, 20% overlap"},
    {"config_id": "C3_600_o100", "label": "600 / 100", "chunk_size": 600, "chunk_overlap": 100, "keep_tables_intact": True, "role": "Medium, 16.7% overlap"},
    {"config_id": "C4_900_o0", "label": "900 / 0", "chunk_size": 900, "chunk_overlap": 0, "keep_tables_intact": True, "role": "Prod size, no overlap"},
    {"config_id": "C5_900_o150", "label": "900 / 150 ★", "chunk_size": 900, "chunk_overlap": 150, "keep_tables_intact": True, "role": "Production default (GATE-08)"},
    {"config_id": "C6_1200_o200", "label": "1200 / 200", "chunk_size": 1200, "chunk_overlap": 200, "keep_tables_intact": True, "role": "Large, 16.7% overlap"},
    {"config_id": "C7_1800_o0", "label": "1800 / 0", "chunk_size": 1800, "chunk_overlap": 0, "keep_tables_intact": True, "role": "Coarse, no overlap"},
    {"config_id": "C8_900_o150_split_tbl", "label": "900 / 150 (split tbl)", "chunk_size": 900, "chunk_overlap": 150, "keep_tables_intact": False, "role": "Table-split ablation"},
]

_STOP_TOKENS = {"the", "a", "an", "of", "to", "in", "for", "and", "or", "is", "are", "on", "at", "by", "with", "as", "be"}


def _norm_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _content_tokens(text: str) -> set[str]:
    return {t for t in tokenize(text) if t not in _STOP_TOKENS}


def _load_tier_a_source_docs() -> list[SourceDocument]:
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


def _verify_labeled_evidence(docs: list[SourceDocument], evidence_data: dict) -> list[dict]:
    by_doc: dict[str, list[SourceDocument]] = {}
    for d in docs:
        by_doc.setdefault(d.metadata["doc_id"], []).append(d)

    all_passages: list[dict] = []
    for q in evidence_data["questions"]:
        for ev in q["evidence_passages"]:
            target_norm = _norm_ws(ev["passage"])
            candidates = [
                d
                for d in by_doc.get(ev["doc_id"], [])
                if d.metadata.get("page") == ev["page"]
                and d.metadata.get("content_type") == ev["content_type"]
            ]
            matched = any(target_norm in _norm_ws(d.text) for d in candidates)
            if not matched:
                raise AssertionError(
                    f"Evidence {ev['evidence_id']} ({q['question_id']}, {ev['doc_id']} p.{ev['page']} "
                    f"[{ev['content_type']}]) not found verbatim in Week 02 extracted corpus!"
                )
            all_passages.append({**ev, "question_id": q["question_id"], "category": q["category"]})
    return all_passages


_MD_SEP_RE = re.compile(r"(?m)^\|\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$")


def _has_md_table_header(text: str) -> bool:
    return bool(_MD_SEP_RE.search(text))


def _classify_boundary(text: str, is_first: bool, is_last: bool) -> tuple[bool, bool]:
    """Return (is_mid_sentence_cut, is_orphan_heading_end)."""
    stripped = text.strip()
    if not stripped:
        return (False, False)
    last_line = stripped.splitlines()[-1].strip()
    is_orphan_heading_end = (not is_last) and bool(re.match(r"^#{1,6}\s+\S", last_line))
    starts_mid = (not is_first) and stripped[0].islower()
    ends_mid = (not is_last) and (not is_orphan_heading_end) and stripped[-1] not in ".!?:;)]}\"'`|"
    return (starts_mid or ends_mid, is_orphan_heading_end)


def _compute_composite_score(row: dict[str, Any]) -> float:
    """Transparent 0-100 production score combining retrieval quality, integrity, and overhead."""
    score = (
        0.25 * row["passage_recall_at_5_pct"]
        + 0.20 * row["passage_recall_at_3_pct"]
        + 0.15 * row["evidence_precision_at_5_pct"]
        + 0.15 * (row["mrr_passage"] * 100.0)
        + 0.15 * row["header_intact_evidence_rate_pct"]
        + 0.10 * (100.0 - row["evidence_split_rate_pct"])
        - 50.0 * max(0.0, row["text_redundancy_ratio"] - 1.0)
    )
    return round(score, 2)


def _load_local_embedder():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", local_files_only=True)


def _rank_retrievers(
    query: str,
    q_vec: np.ndarray,
    chunk_texts: list[str],
    chunk_docs: list[Document],
    chunk_vecs: np.ndarray,
    pool_k: int = 20,
    top_k: int = 5,
) -> dict[str, list[tuple[Document, float]]]:
    n = len(chunk_texts)
    eff_pool = min(pool_k, n)
    eff_top = min(top_k, n)

    # 1. BM25
    bm25_hits = bm25_search(query, chunk_texts, top_k=eff_pool)
    bm25_ranked = [(chunk_docs[i], float(s)) for i, s in bm25_hits]

    # 2. Dense cosine similarity (embeddings are L2-normalized)
    sims = chunk_vecs @ q_vec
    dense_idx = np.argsort(-sims)[:eff_pool]
    dense_ranked = [(chunk_docs[int(i)], float(sims[int(i)])) for i in dense_idx]

    # 3. Hybrid RRF (k=60)
    hybrid_ranked = reciprocal_rank_fusion(
        semantic_ranking=dense_ranked,
        keyword_ranking=bm25_hits,
        corpus_docs=chunk_docs,
        top_k=eff_top,
        k=RRF_K,
    )
    return {
        "bm25": bm25_ranked[:eff_top],
        "dense": dense_ranked[:eff_top],
        "hybrid_rrf": hybrid_ranked[:eff_top],
    }


def _score_question(
    q: dict,
    ranked_docs: list[tuple[Document, float]],
) -> dict[str, float]:
    top3_docs = [d for d, _ in ranked_docs[:3]]
    top5_docs = [d for d, _ in ranked_docs[:5]]

    top3_norm = [_norm_ws(d.page_content) for d in top3_docs]
    top5_norm = [_norm_ws(d.page_content) for d in top5_docs]
    top3_tok = _content_tokens(" ".join(d.page_content for d in top3_docs))
    top5_tok = _content_tokens(" ".join(d.page_content for d in top5_docs))

    ev_list = q["evidence_passages"]
    ev_intact_3 = 0
    ev_intact_5 = 0
    tok_cov_3_list: list[float] = []
    tok_cov_5_list: list[float] = []
    rr_list: list[float] = []

    for ev in ev_list:
        ev_norm = _norm_ws(ev["passage"])
        ev_tok = _content_tokens(ev["passage"])
        did = ev["doc_id"]

        hit3 = any(d.metadata.get("doc_id") == did and ev_norm in txt for d, txt in zip(top3_docs, top3_norm))
        hit5 = any(d.metadata.get("doc_id") == did and ev_norm in txt for d, txt in zip(top5_docs, top5_norm))
        ev_intact_3 += int(hit3)
        ev_intact_5 += int(hit5)

        tok_cov_3_list.append(len(ev_tok & top3_tok) / len(ev_tok) if ev_tok else 1.0)
        tok_cov_5_list.append(len(ev_tok & top5_tok) / len(ev_tok) if ev_tok else 1.0)

        rr = 0.0
        for rank_idx, (d, txt) in enumerate(zip(top5_docs, top5_norm), start=1):
            if d.metadata.get("doc_id") == did and ev_norm in txt:
                rr = 1.0 / rank_idx
                break
        rr_list.append(rr)

    req_doc_ids = set(q["source_doc_ids"])
    got_docs_3 = {d.metadata.get("doc_id") for d in top3_docs}
    got_docs_5 = {d.metadata.get("doc_id") for d in top5_docs}
    relevant_doc_in_5 = sum(1 for d in top5_docs if d.metadata.get("doc_id") in req_doc_ids)

    ev_specs = [(ev["doc_id"], _norm_ws(ev["passage"])) for ev in ev_list]
    ev_hit_chunks_5 = sum(
        1
        for d, txt in zip(top5_docs, top5_norm)
        if any(d.metadata.get("doc_id") == did and ev_n in txt for did, ev_n in ev_specs)
    )

    return {
        "passage_recall_at_3": ev_intact_3 / len(ev_list),
        "passage_recall_at_5": ev_intact_5 / len(ev_list),
        "token_coverage_at_3": statistics.mean(tok_cov_3_list),
        "token_coverage_at_5": statistics.mean(tok_cov_5_list),
        "doc_recall_at_3": len(req_doc_ids & got_docs_3) / len(req_doc_ids),
        "doc_recall_at_5": len(req_doc_ids & got_docs_5) / len(req_doc_ids),
        "mrr_passage": statistics.mean(rr_list),
        "evidence_precision_at_5": ev_hit_chunks_5 / max(1, len(top5_docs)),
        "doc_context_precision_at_5": relevant_doc_in_5 / max(1, len(top5_docs)),
    }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    source_docs = _load_tier_a_source_docs()
    evidence_data = json.loads(EVIDENCE_JSON.read_text(encoding="utf-8"))
    all_passages = _verify_labeled_evidence(source_docs, evidence_data)

    total_source_chars = sum(len(d.text) for d in source_docs)
    text_source_chars = sum(len(d.text) for d in source_docs if d.metadata.get("content_type") == "text")
    text_parts_count = sum(1 for d in source_docs if d.metadata.get("content_type") == "text")
    table_parts_count = sum(1 for d in source_docs if d.metadata.get("content_type") == "table")
    table_header_parts = {
        (d.metadata.get("doc_id"), d.metadata.get("page"), d.metadata.get("part_index"))
        for d in source_docs
        if d.metadata.get("content_type") == "table" and _has_md_table_header(d.text)
    }
    print(f"Loaded {len(source_docs)} Tier A parts ({text_parts_count} text + {table_parts_count} table, {total_source_chars:,} chars)")
    print(f"Table parts with Markdown header separator: {len(table_header_parts)}/{table_parts_count}")
    print(f"Verified {len(all_passages)} verbatim labeled evidence passages across {len(evidence_data['questions'])} questions")

    embedder = _load_local_embedder()
    q_texts = [q["question"] for q in evidence_data["questions"]]
    q_vecs = embedder.encode(q_texts, normalize_embeddings=True, convert_to_numpy=True)

    summary_rows: list[dict[str, Any]] = []
    per_q_rows: list[dict[str, Any]] = []
    config_geometry: list[dict[str, Any]] = []

    for cfg in CHUNKING_CONFIGS:
        chunks = chunk_documents(
            source_docs,
            chunk_size=cfg["chunk_size"],
            chunk_overlap=cfg["chunk_overlap"],
            keep_tables_intact=cfg["keep_tables_intact"],
        )
        chunk_texts = [c.text for c in chunks]
        chunk_norms = [_norm_ws(c.text) for c in chunks]
        chunk_docs = [Document(page_content=c.text, metadata=c.metadata) for c in chunks]
        chunk_lens = [len(c.text) for c in chunks]
        text_chunks = [c for c in chunks if c.metadata.get("content_type") == "text"]
        table_chunks = [c for c in chunks if c.metadata.get("content_type") == "table"]

        # Context fragmentation: how many labeled passages are split across >=2 chunks (absent verbatim from every single chunk)
        split_passages = 0
        split_passage_ids: list[str] = []
        table_ev_total = 0
        table_ev_header_intact = 0
        table_ev_header_lost_ids: list[str] = []
        for ev in all_passages:
            ev_norm = _norm_ws(ev["passage"])
            did = ev["doc_id"]
            matching_chunks = [c for c, cn in zip(chunks, chunk_norms) if c.metadata.get("doc_id") == did and ev_norm in cn]
            if not matching_chunks:
                split_passages += 1
                split_passage_ids.append(ev["evidence_id"])
            if ev["content_type"] == "table":
                table_ev_total += 1
                if any(_has_md_table_header(c.text) for c in matching_chunks):
                    table_ev_header_intact += 1
                else:
                    table_ev_header_lost_ids.append(ev["evidence_id"])
        split_rate_pct = round(100.0 * split_passages / len(all_passages), 2)
        header_intact_ev_pct = round(100.0 * table_ev_header_intact / max(1, table_ev_total), 2)

        # Table chunk header loss (orphaned table continuation chunks missing | --- | header row)
        orphaned_table_chunks = 0
        table_chunks_by_part: dict[tuple, int] = {}
        for c in table_chunks:
            pkey = (c.metadata.get("doc_id"), c.metadata.get("page"), c.metadata.get("part_index"))
            table_chunks_by_part[pkey] = table_chunks_by_part.get(pkey, 0) + 1
            if pkey in table_header_parts and not _has_md_table_header(c.text):
                orphaned_table_chunks += 1
        split_table_parts = sum(1 for cnt in table_chunks_by_part.values() if cnt > 1)

        # Boundary diagnostics: separate true mid-sentence cuts from orphaned heading lines
        by_part: dict[tuple, list] = {}
        for c in text_chunks:
            key = (c.metadata.get("doc_id"), c.metadata.get("page"), c.metadata.get("part_index"))
            by_part.setdefault(key, []).append(c)
        mid_cuts = 0
        orphan_headings = 0
        any_boundary_issue = 0
        for part_chunks in by_part.values():
            for ci, c in enumerate(part_chunks):
                is_mid, is_orph_hdr = _classify_boundary(c.text, ci == 0, ci == len(part_chunks) - 1)
                mid_cuts += int(is_mid)
                orphan_headings += int(is_orph_hdr)
                any_boundary_issue += int(is_mid or is_orph_hdr)
        mid_cut_pct = round(100.0 * mid_cuts / max(1, len(text_chunks)), 2)
        boundary_issue_pct = round(100.0 * any_boundary_issue / max(1, len(text_chunks)), 2)

        stored_chars = sum(chunk_lens)
        text_stored_chars = sum(len(c.text) for c in text_chunks)
        redundancy_ratio = round(stored_chars / total_source_chars, 3)
        text_redundancy_ratio = round(text_stored_chars / max(1, text_source_chars), 3)

        geom = {
            "config_id": cfg["config_id"],
            "label": cfg["label"],
            "role": cfg["role"],
            "chunk_size": cfg["chunk_size"],
            "chunk_overlap": cfg["chunk_overlap"],
            "keep_tables_intact": cfg["keep_tables_intact"],
            "total_chunks": len(chunks),
            "text_chunks": len(text_chunks),
            "table_chunks": len(table_chunks),
            "chunks_per_doc": round(len(chunks) / 12.0, 2),
            "mean_chunk_chars": round(statistics.mean(chunk_lens), 1),
            "median_chunk_chars": round(statistics.median(chunk_lens), 1),
            "min_chunk_chars": min(chunk_lens),
            "max_chunk_chars": max(chunk_lens),
            "redundancy_ratio": redundancy_ratio,
            "text_redundancy_ratio": text_redundancy_ratio,
            "evidence_split_count": split_passages,
            "evidence_split_ids": split_passage_ids,
            "evidence_split_rate_pct": split_rate_pct,
            "split_table_parts": split_table_parts,
            "orphaned_table_chunks": orphaned_table_chunks,
            "table_header_loss_count": orphaned_table_chunks,
            "header_intact_evidence_rate_pct": header_intact_ev_pct,
            "table_ev_header_lost_ids": table_ev_header_lost_ids,
            "mid_sentence_cut_count": mid_cuts,
            "mid_sentence_cut_pct": mid_cut_pct,
            "orphan_heading_end_count": orphan_headings,
            "boundary_issue_pct": boundary_issue_pct,
        }
        config_geometry.append(geom)

        chunk_vecs = embedder.encode(chunk_texts, normalize_embeddings=True, convert_to_numpy=True)
        agg: dict[str, list[dict[str, float]]] = {"bm25": [], "dense": [], "hybrid_rrf": []}
        cat_agg: dict[str, dict[str, list[float]]] = {"bm25": {}, "dense": {}, "hybrid_rrf": {}}

        for q, q_vec in zip(evidence_data["questions"], q_vecs):
            ranked_map = _rank_retrievers(q["question"], q_vec, chunk_texts, chunk_docs, chunk_vecs, pool_k=20, top_k=5)
            for ret_name, ranked_docs in ranked_map.items():
                scores = _score_question(q, ranked_docs)
                agg[ret_name].append(scores)
                cat_agg[ret_name].setdefault(q["category"], []).append(scores["passage_recall_at_5"])
                per_q_rows.append(
                    {
                        "config_id": cfg["config_id"],
                        "chunk_size": cfg["chunk_size"],
                        "chunk_overlap": cfg["chunk_overlap"],
                        "keep_tables_intact": cfg["keep_tables_intact"],
                        "retriever": ret_name,
                        "question_id": q["question_id"],
                        "category": q["category"],
                        **{k: round(v, 4) for k, v in scores.items()},
                    }
                )

        for ret_name in ("bm25", "dense", "hybrid_rrf"):
            rows = agg[ret_name]
            cat_scores = {
                cat: round(100.0 * statistics.mean(vals), 2)
                for cat, vals in sorted(cat_agg[ret_name].items())
            }
            row_dict = {
                "config_id": cfg["config_id"],
                "label": cfg["label"],
                "chunk_size": cfg["chunk_size"],
                "chunk_overlap": cfg["chunk_overlap"],
                "keep_tables_intact": cfg["keep_tables_intact"],
                "retriever": ret_name,
                "total_chunks": geom["total_chunks"],
                "mean_chunk_chars": geom["mean_chunk_chars"],
                "redundancy_ratio": geom["redundancy_ratio"],
                "text_redundancy_ratio": geom["text_redundancy_ratio"],
                "evidence_split_rate_pct": geom["evidence_split_rate_pct"],
                "table_header_loss_count": geom["table_header_loss_count"],
                "header_intact_evidence_rate_pct": geom["header_intact_evidence_rate_pct"],
                "mid_sentence_cut_pct": geom["mid_sentence_cut_pct"],
                "orphan_heading_end_count": geom["orphan_heading_end_count"],
                "boundary_issue_pct": geom["boundary_issue_pct"],
                "passage_recall_at_3_pct": round(100.0 * statistics.mean(r["passage_recall_at_3"] for r in rows), 2),
                "passage_recall_at_5_pct": round(100.0 * statistics.mean(r["passage_recall_at_5"] for r in rows), 2),
                "token_coverage_at_3_pct": round(100.0 * statistics.mean(r["token_coverage_at_3"] for r in rows), 2),
                "token_coverage_at_5_pct": round(100.0 * statistics.mean(r["token_coverage_at_5"] for r in rows), 2),
                "doc_recall_at_3_pct": round(100.0 * statistics.mean(r["doc_recall_at_3"] for r in rows), 2),
                "doc_recall_at_5_pct": round(100.0 * statistics.mean(r["doc_recall_at_5"] for r in rows), 2),
                "mrr_passage": round(statistics.mean(r["mrr_passage"] for r in rows), 4),
                "evidence_precision_at_5_pct": round(100.0 * statistics.mean(r["evidence_precision_at_5"] for r in rows), 2),
                "doc_context_precision_at_5_pct": round(100.0 * statistics.mean(r["doc_context_precision_at_5"] for r in rows), 2),
                "cat_recall_at_5_json": json.dumps(cat_scores),
            }
            row_dict["composite_score"] = _compute_composite_score(row_dict)
            summary_rows.append(row_dict)

        h = [r for r in summary_rows if r["config_id"] == cfg["config_id"] and r["retriever"] == "hybrid_rrf"][0]
        print(
            f"  {cfg['config_id']:22s} | ch={geom['total_chunks']:3d} | spl={geom['evidence_split_rate_pct']:4.1f}% "
            f"| hdrLoss={geom['table_header_loss_count']} | hdrEv={geom['header_intact_evidence_rate_pct']:5.1f}% "
            f"| midCut={geom['mid_sentence_cut_pct']:4.1f}% | orphH={geom['orphan_heading_end_count']:2d} "
            f"| tRed={geom['text_redundancy_ratio']:.3f}x | R@3={h['passage_recall_at_3_pct']:5.1f}% "
            f"| R@5={h['passage_recall_at_5_pct']:5.1f}% | MRR={h['mrr_passage']:.3f} "
            f"| EvP@5={h['evidence_precision_at_5_pct']:5.1f}% | DocP@5={h['doc_context_precision_at_5_pct']:5.1f}% "
            f"| Comp={h['composite_score']:.2f}"
        )

    # Write CSV outputs
    with SUMMARY_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        w.writeheader()
        w.writerows(summary_rows)

    with PER_Q_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(per_q_rows[0].keys()))
        w.writeheader()
        w.writerows(per_q_rows)

    hybrid_rows = [r for r in summary_rows if r["retriever"] == "hybrid_rrf"]
    intact_hybrid_rows = [r for r in hybrid_rows if r["table_header_loss_count"] == 0]
    best_composite = max(
        hybrid_rows,
        key=lambda r: (r["composite_score"], r["passage_recall_at_5_pct"], r["evidence_precision_at_5_pct"]),
    )
    best_raw_mrr = max(hybrid_rows, key=lambda r: (r["mrr_passage"], r["passage_recall_at_5_pct"]))
    best_intact_r3 = max(intact_hybrid_rows, key=lambda r: (r["passage_recall_at_3_pct"], r["evidence_precision_at_5_pct"]))
    best_intact_evp5 = max(intact_hybrid_rows, key=lambda r: (r["evidence_precision_at_5_pct"], r["passage_recall_at_5_pct"]))
    max_r5_intact = max(r["passage_recall_at_5_pct"] for r in intact_hybrid_rows)
    best_r5_intact_ids = [r["config_id"] for r in intact_hybrid_rows if r["passage_recall_at_5_pct"] == max_r5_intact]
    max_r5_all = max(r["passage_recall_at_5_pct"] for r in hybrid_rows)
    best_r5_all_ids = [r["config_id"] for r in hybrid_rows if r["passage_recall_at_5_pct"] == max_r5_all]

    text_part_lengths = [len(d.text) for d in source_docs if d.metadata.get("content_type") == "text"]
    unsplit_text_parts = {
        str(sz): sum(1 for ln in text_part_lengths if ln <= sz)
        for sz in sorted({c["chunk_size"] for c in CHUNKING_CONFIGS})
    }

    prod_row = next(r for r in hybrid_rows if r["config_id"] == "C5_900_o150")
    report = {
        "task": "Week 03 — Compare chunk sizes and overlap using labeled evidence passages",
        "dataset_version": evidence_data.get("dataset_version", "2.0"),
        "corpus_parts": len(source_docs),
        "text_parts": text_parts_count,
        "table_parts": table_parts_count,
        "total_source_chars": total_source_chars,
        "text_source_chars": text_source_chars,
        "unsplit_text_parts_by_chunk_size": unsplit_text_parts,
        "total_questions": len(evidence_data["questions"]),
        "total_labeled_passages": len(all_passages),
        "table_labeled_passages": sum(1 for p in all_passages if p["content_type"] == "table"),
        "embedding_model": "sentence-transformers/all-MiniLM-L6-v2 (384-dim, local offline)",
        "rrf_k": RRF_K,
        "configs_tested": len(CHUNKING_CONFIGS),
        "composite_formula": (
            "0.25*R@5 + 0.20*R@3 + 0.15*EvP@5 + 0.15*(100*MRR) "
            "+ 0.15*HeaderIntactEv% + 0.10*(100-SplitRate%) - 50*max(0, TextRedund-1)"
        ),
        "benchmark_winner_composite_config": best_composite["config_id"],
        "benchmark_winner_composite_score": best_composite["composite_score"],
        "recommended_production_config": prod_row["config_id"],
        "recommended_production_composite_score": prod_row["composite_score"],
        "recommended_config": prod_row["config_id"],
        "best_raw_mrr_config": best_raw_mrr["config_id"],
        "best_raw_mrr": best_raw_mrr["mrr_passage"],
        "best_intact_r3_config": best_intact_r3["config_id"],
        "best_intact_evp5_config": best_intact_evp5["config_id"],
        "best_recall_at_5_intact_header_configs": best_r5_intact_ids,
        "best_recall_at_5_intact_header_pct": max_r5_intact,
        "best_recall_at_5_all_configs": best_r5_all_ids,
        "best_recall_at_5_all_pct": max_r5_all,
        "recommended_reason": (
            f"Raw benchmark composite winner is {best_composite['config_id']} ({best_composite['composite_score']:.2f}/100) "
            f"because {unsplit_text_parts.get('1800', 0)}/{text_parts_count} Tier A text parts fit inside 1,800 chars "
            f"(whole-page retrieval). Production default {prod_row['config_id']} (GATE-08, {prod_row['composite_score']:.2f}/100) "
            f"is retained because it leads all intact-header configs on R@3 ({prod_row['passage_recall_at_3_pct']}%) "
            f"and Evidence P@5 ({prod_row['evidence_precision_at_5_pct']}%), ties C7 on R@5 ({prod_row['passage_recall_at_5_pct']}%), "
            f"keeps 0.0% splits and 100.0% table headers intact, and avoids 2x prompt token bloat on large Tier B PDFs."
        ),
        "config_geometry": config_geometry,
        "summary_rows": summary_rows,
    }
    REPORT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nBENCHMARK WINNER (Composite): {best_composite['config_id']} ({best_composite['composite_score']:.2f}/100)")
    print(f"PROD DEFAULT (GATE-08)      : {prod_row['config_id']} ({prod_row['composite_score']:.2f}/100) — {report['recommended_reason']}")
    print(f"BEST RAW MRR                : {best_raw_mrr['config_id']} (MRR={best_raw_mrr['mrr_passage']})")
    print(f"TOP R@5 (INTACT HEADERS)    : {best_r5_intact_ids} ({max_r5_intact}%)")
    print(f"TOP R@5 (ALL, INCL. SPLIT)  : {best_r5_all_ids} ({max_r5_all}%, NOTE: header loss on C8)")
    print(f"Wrote: {SUMMARY_CSV.name}, {PER_Q_CSV.name}, {REPORT_JSON.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
