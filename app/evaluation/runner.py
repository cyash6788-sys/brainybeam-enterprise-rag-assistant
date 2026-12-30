"""
RAGAS evaluation runner.

Runs each question in the eval dataset through the RAG pipeline,
collects (question, answer, contexts, ground_truth, grounded), then scores
with four RAGAS metrics and computes unsupported-claim rate.

Metrics:
  context_precision       — of chunks retrieved, what fraction were relevant?
  context_recall          — did retrieved chunks cover all facts in ground truth?
  faithfulness            — does the answer only state things supported by context?
  answer_relevancy        — does the answer actually address what was asked?
  unsupported_claim_rate  — % of answers where grounded == False or faithfulness < 0.7
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

DATASET_PATH = Path(__file__).parent.parent.parent / "tests" / "eval_dataset.json"
UNSUPPORTED_FAITHFULNESS_THRESHOLD = 0.7


@dataclass
class QuestionResult:
    question: str
    answer: str
    contexts: list[str]
    ground_truth: str
    latency_ms: float
    grounded: bool = True
    # RAGAS scores filled in after batch scoring
    context_precision: float | None = None
    context_recall: float | None = None
    faithfulness: float | None = None
    answer_relevancy: float | None = None

    @property
    def unsupported_claim(self) -> bool:
        if not self.grounded:
            return True
        if self.faithfulness is not None and self.faithfulness < UNSUPPORTED_FAITHFULNESS_THRESHOLD:
            return True
        return False


@dataclass
class EvalResult:
    search_mode: str
    top_k: int
    config_label: str = ""
    chunk_size: int = 900
    reranker_enabled: bool = True
    rows: list[QuestionResult] = field(default_factory=list)
    # Aggregate scores (mean across all questions)
    context_precision: float | None = None
    context_recall: float | None = None
    faithfulness: float | None = None
    answer_relevancy: float | None = None
    unsupported_claim_rate: float | None = None
    mean_latency_ms: float | None = None

    def summary(self) -> dict:
        label = self.config_label or (
            f"{self.search_mode}_{'rerank' if self.reranker_enabled else 'norerank'}_k{self.top_k}"
        )
        return {
            "config_label": label,
            "search_mode": self.search_mode,
            "top_k": self.top_k,
            "chunk_size": self.chunk_size,
            "reranker_enabled": self.reranker_enabled,
            "n_questions": len(self.rows),
            "context_precision": round(self.context_precision or 0, 4),
            "context_recall": round(self.context_recall or 0, 4),
            "faithfulness": round(self.faithfulness or 0, 4),
            "answer_relevancy": round(self.answer_relevancy or 0, 4),
            "unsupported_claim_rate": round(self.unsupported_claim_rate or 0, 2),
            "mean_latency_ms": round(self.mean_latency_ms or 0, 1),
        }


def compute_unsupported_claim_rate(rows: list[QuestionResult]) -> float:
    """Return % of questions where grounded == False or faithfulness < 0.7."""
    if not rows:
        return 0.0
    flagged = sum(1 for row in rows if row.unsupported_claim)
    return round((flagged / len(rows)) * 100.0, 2)


def run_evaluation(
    search_mode: Literal["semantic", "hybrid", "auto"] = "hybrid",
    top_k: int = 4,
    dataset_path: Path | None = None,
    reranker_backend: str | None = None,
    config_label: str | None = None,
) -> EvalResult:
    """
    Run every question in the eval dataset through the RAG pipeline,
    then score with RAGAS. Returns an EvalResult.
    """
    from app.config import get_settings
    from app.retrieval.models import AccessFilter
    from app.retrieval.qa import answer_question

    prev_reranker = os.environ.get("RERANKER_BACKEND")
    if reranker_backend is not None:
        os.environ["RERANKER_BACKEND"] = reranker_backend
        get_settings.cache_clear()

    try:
        settings = get_settings()
        effective_reranker = settings.reranker_backend
        reranker_enabled = (search_mode != "semantic") and (effective_reranker != "none")
        label = config_label or (
            f"{search_mode}_{'rerank' if reranker_enabled else 'norerank'}_k{top_k}"
        )

        # Admin filter — eval needs to reach all docs
        admin_filter = AccessFilter(
            departments=["hr", "security", "support", "product", "finance", "all", "general"],
            max_access_level=3,
        )

        path = dataset_path or DATASET_PATH
        dataset = json.loads(path.read_text(encoding="utf-8"))

        result = EvalResult(
            search_mode=search_mode,
            top_k=top_k,
            config_label=label,
            chunk_size=settings.chunk_size,
            reranker_enabled=reranker_enabled,
        )

        print(f"\nRunning {len(dataset)} questions  [config={label}, search_mode={search_mode}, top_k={top_k}, reranker={effective_reranker}]")
        print("-" * 72)

        for i, item in enumerate(dataset, 1):
            question = item["question"]
            ground_truth = item["ground_truth"]

            t0 = time.perf_counter()
            ask_result = answer_question(
                question,
                top_k=top_k,
                search_mode=search_mode,
                access_filter=admin_filter,
            )
            latency_ms = (time.perf_counter() - t0) * 1000

            contexts_text = _fetch_context_texts(question, top_k, search_mode, admin_filter)

            row = QuestionResult(
                question=question,
                answer=ask_result.answer,
                contexts=contexts_text,
                ground_truth=ground_truth,
                latency_ms=latency_ms,
                grounded=ask_result.grounded,
            )
            result.rows.append(row)
            print(f"  [{i:2d}/{len(dataset)}] {question[:60]}{'...' if len(question)>60 else ''}")
            print(f"         latency: {latency_ms:.0f}ms  |  grounded={ask_result.grounded}  |  answer: {ask_result.answer[:80]}...")

        print("\nScoring with RAGAS...")
        _score_with_ragas(result)

        result.mean_latency_ms = sum(r.latency_ms for r in result.rows) / len(result.rows) if result.rows else 0.0
        result.unsupported_claim_rate = compute_unsupported_claim_rate(result.rows)
        return result
    finally:
        if reranker_backend is not None:
            if prev_reranker is None:
                os.environ.pop("RERANKER_BACKEND", None)
            else:
                os.environ["RERANKER_BACKEND"] = prev_reranker
            get_settings.cache_clear()


def _fetch_context_texts(
    question: str, top_k: int, search_mode: str, access_filter
) -> list[str]:
    """Re-run retrieval to get chunk text (AskResponse only returns source names)."""
    from app.retrieval.qa import _retrieve, resolve_search_mode

    resolved_mode, _ = resolve_search_mode(question, search_mode)
    matches = _retrieve(question, top_k, resolved_mode, access_filter)
    return [doc.page_content for doc, _score in matches]


def _score_with_ragas(result: EvalResult) -> None:
    """Call RAGAS and write per-question + aggregate scores back into result."""
    from datasets import Dataset
    from langchain_openai import ChatOpenAI
    from ragas import evaluate
    from ragas.metrics import (
        answer_relevancy,
        context_precision,
        context_recall,
        faithfulness,
    )

    from app.config import get_settings
    from app.llm import get_embeddings

    settings = get_settings()

    llm = ChatOpenAI(
        model=settings.openai_chat_model,
        openai_api_key=settings.openai_api_key or ("ollama" if settings.openai_base_url else ""),
        base_url=settings.openai_base_url or None,
    )
    embeddings = get_embeddings()

    hf_dataset = Dataset.from_dict({
        "question":     [r.question for r in result.rows],
        "answer":       [r.answer for r in result.rows],
        "contexts":     [r.contexts for r in result.rows],
        "ground_truth": [r.ground_truth for r in result.rows],
    })

    scores = evaluate(
        hf_dataset,
        metrics=[context_precision, context_recall, faithfulness, answer_relevancy],
        llm=llm,
        embeddings=embeddings,
    )

    scores_df = scores.to_pandas()

    for i, row in enumerate(result.rows):
        row.context_precision = float(scores_df.iloc[i]["context_precision"])
        row.context_recall    = float(scores_df.iloc[i]["context_recall"])
        row.faithfulness      = float(scores_df.iloc[i]["faithfulness"])
        row.answer_relevancy  = float(scores_df.iloc[i]["answer_relevancy"])

    result.context_precision = float(scores_df["context_precision"].mean())
    result.context_recall    = float(scores_df["context_recall"].mean())
    result.faithfulness      = float(scores_df["faithfulness"].mean())
    result.answer_relevancy  = float(scores_df["answer_relevancy"].mean())
