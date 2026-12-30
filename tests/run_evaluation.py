"""
Evaluate the RAG pipeline and compare search modes / retrieval configurations.

Usage:
  python tests/run_evaluation.py                        # compare semantic vs hybrid
  python tests/run_evaluation.py --mode hybrid          # single mode
  python tests/run_evaluation.py --mode semantic        # single mode
  python tests/run_evaluation.py --top-k 6              # change top_k
  python tests/run_evaluation.py --sweep --top-k 3,5,8  # full config sweep
"""
import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

# Make sure project root is on sys.path when run directly
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.evaluation.runner import EvalResult, compute_unsupported_claim_rate, run_evaluation

CSV_COLUMNS = [
    "timestamp",
    "record_type",
    "config_label",
    "search_mode",
    "top_k",
    "chunk_size",
    "reranker_enabled",
    "question",
    "ground_truth",
    "answer",
    "grounded",
    "context_precision",
    "context_recall",
    "faithfulness",
    "answer_relevancy",
    "unsupported_claim_rate",
    "latency_ms",
    "mean_latency_ms",
]


def parse_top_k_values(raw: str | None, sweep: bool) -> list[int]:
    if raw is None:
        return [3, 5, 8] if sweep else [4]
    values = [int(part.strip()) for part in raw.split(",") if part.strip()]
    if not values or any(v < 1 for v in values):
        raise ValueError(f"Invalid --top-k value: {raw!r}")
    return values


def print_summary_table(results: list[EvalResult]) -> None:
    col = 16
    metrics = [
        "context_precision",
        "context_recall",
        "faithfulness",
        "answer_relevancy",
        "unsupported_claim_rate",
        "mean_latency_ms",
    ]
    labels = [
        "ctx_precision",
        "ctx_recall",
        "faithfulness",
        "answer_relev",
        "unsup_rate(%)",
        "latency(ms)",
    ]

    header = f"{'config':<24}" + "".join(f"{l:>{col}}" for l in labels)
    print("\n" + "=" * len(header))
    print("RESULTS SUMMARY")
    print("=" * len(header))
    print(header)
    print("-" * len(header))

    for r in results:
        s = r.summary()
        row = f"{s['config_label']:<24}"
        for m in metrics:
            val = s[m]
            row += f"{val:>{col}.4f}" if isinstance(val, float) else f"{val:>{col}}"
        print(row)

    print("=" * len(header))


def print_per_question(result: EvalResult) -> None:
    print(f"\nPer-question breakdown  [{result.summary()['config_label']}]")
    print("-" * 80)
    for i, row in enumerate(result.rows, 1):
        print(f"\n[{i}] {row.question}")
        print(
            f"    ctx_prec={row.context_precision or 0:.3f}  "
            f"ctx_rec={row.context_recall or 0:.3f}  "
            f"faithful={row.faithfulness or 0:.3f}  "
            f"ans_rel={row.answer_relevancy or 0:.3f}  "
            f"grounded={row.grounded}  {row.latency_ms:.0f}ms"
        )
        print(f"    answer: {row.answer[:120]}{'...' if len(row.answer)>120 else ''}")


def save_report(results: list[EvalResult], out_dir: Path | None = None) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    target_dir = out_dir or Path("tests/eval_reports")
    target_dir.mkdir(parents=True, exist_ok=True)
    out_path = target_dir / f"eval_{timestamp}.json"

    report = {
        "timestamp": timestamp,
        "results": [
            {
                "summary": r.summary(),
                "rows": [
                    {
                        "question": row.question,
                        "answer": row.answer,
                        "ground_truth": row.ground_truth,
                        "grounded": row.grounded,
                        "unsupported_claim": row.unsupported_claim,
                        "context_precision": row.context_precision,
                        "context_recall": row.context_recall,
                        "faithfulness": row.faithfulness,
                        "answer_relevancy": row.answer_relevancy,
                        "latency_ms": row.latency_ms,
                    }
                    for row in r.rows
                ],
            }
            for r in results
        ],
    }

    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return out_path


def export_results_csv(
    results: list[EvalResult],
    out_path: Path | None = None,
) -> Path:
    """
    Export both aggregate and per-question metrics to CSV (tests/eval_reports/eval_results.csv).
    """
    target_path = out_path or Path("tests/eval_reports/eval_results.csv")
    target_path.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).isoformat()

    csv_rows: list[dict] = []
    for result in results:
        if result.unsupported_claim_rate is None and result.rows:
            result.unsupported_claim_rate = compute_unsupported_claim_rate(result.rows)
        summary = result.summary()

        # Aggregate row
        csv_rows.append(
            {
                "timestamp": timestamp,
                "record_type": "aggregate",
                "config_label": summary["config_label"],
                "search_mode": summary["search_mode"],
                "top_k": summary["top_k"],
                "chunk_size": summary["chunk_size"],
                "reranker_enabled": summary["reranker_enabled"],
                "question": "",
                "ground_truth": "",
                "answer": "",
                "grounded": "",
                "context_precision": summary["context_precision"],
                "context_recall": summary["context_recall"],
                "faithfulness": summary["faithfulness"],
                "answer_relevancy": summary["answer_relevancy"],
                "unsupported_claim_rate": summary["unsupported_claim_rate"],
                "latency_ms": "",
                "mean_latency_ms": summary["mean_latency_ms"],
            }
        )

        # Per-question rows
        for row in result.rows:
            csv_rows.append(
                {
                    "timestamp": timestamp,
                    "record_type": "question",
                    "config_label": summary["config_label"],
                    "search_mode": summary["search_mode"],
                    "top_k": summary["top_k"],
                    "chunk_size": summary["chunk_size"],
                    "reranker_enabled": summary["reranker_enabled"],
                    "question": row.question,
                    "ground_truth": row.ground_truth,
                    "answer": row.answer,
                    "grounded": row.grounded,
                    "context_precision": row.context_precision,
                    "context_recall": row.context_recall,
                    "faithfulness": row.faithfulness,
                    "answer_relevancy": row.answer_relevancy,
                    "unsupported_claim_rate": 100.0 if row.unsupported_claim else 0.0,
                    "latency_ms": round(row.latency_ms, 2),
                    "mean_latency_ms": summary["mean_latency_ms"],
                }
            )

    with target_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(csv_rows)

    return target_path


def save_eval_runs_to_db(results: list[EvalResult]) -> int:
    """Insert aggregate evaluation rows into PostgreSQL eval_runs when reachable."""
    try:
        import psycopg
        from app.config import get_settings

        settings = get_settings()
        with psycopg.connect(settings.postgres_url, connect_timeout=3) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS eval_runs (
                    id                     SERIAL PRIMARY KEY,
                    created_at             TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    config_label           TEXT NOT NULL,
                    search_mode            TEXT NOT NULL,
                    top_k                  INTEGER NOT NULL,
                    chunk_size             INTEGER NOT NULL,
                    reranker_enabled       BOOLEAN NOT NULL,
                    context_precision      DOUBLE PRECISION,
                    context_recall         DOUBLE PRECISION,
                    faithfulness           DOUBLE PRECISION,
                    answer_relevancy       DOUBLE PRECISION,
                    unsupported_claim_rate DOUBLE PRECISION,
                    mean_latency_ms        DOUBLE PRECISION
                )
                """
            )
            inserted = 0
            for result in results:
                s = result.summary()
                conn.execute(
                    """
                    INSERT INTO eval_runs (
                        config_label, search_mode, top_k, chunk_size, reranker_enabled,
                        context_precision, context_recall, faithfulness, answer_relevancy,
                        unsupported_claim_rate, mean_latency_ms
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        s["config_label"],
                        s["search_mode"],
                        s["top_k"],
                        s["chunk_size"],
                        s["reranker_enabled"],
                        s["context_precision"],
                        s["context_recall"],
                        s["faithfulness"],
                        s["answer_relevancy"],
                        s["unsupported_claim_rate"],
                        s["mean_latency_ms"],
                    ),
                )
                inserted += 1
            conn.commit()
            return inserted
    except Exception as exc:
        print(f"Skipping PostgreSQL eval_runs insert (DB unreachable or error): {exc}")
        return 0


def build_sweep_configs(top_k_values: list[int]) -> list[dict]:
    """Generate retrieval configs comparing semantic vs hybrid and reranker=none vs local."""
    configs: list[dict] = []
    for k in top_k_values:
        configs.append({
            "search_mode": "semantic",
            "top_k": k,
            "reranker_backend": "none",
            "config_label": f"semantic_k{k}",
        })
        configs.append({
            "search_mode": "hybrid",
            "top_k": k,
            "reranker_backend": "none",
            "config_label": f"hybrid_norerank_k{k}",
        })
        configs.append({
            "search_mode": "hybrid",
            "top_k": k,
            "reranker_backend": "local",
            "config_label": f"hybrid_rerank_k{k}",
        })
    return configs


def main():
    parser = argparse.ArgumentParser(description="Evaluate RAG pipeline with RAGAS metrics")
    parser.add_argument(
        "--mode",
        choices=["semantic", "hybrid", "auto", "compare"],
        default="compare",
        help="search mode to evaluate, or 'compare' to run both (default)",
    )
    parser.add_argument(
        "--sweep",
        action="store_true",
        help="sweep semantic vs hybrid, reranker=none vs local, across --top-k values",
    )
    parser.add_argument(
        "--top-k",
        type=str,
        default=None,
        help="top_k integer or comma-separated list for sweep (e.g. 4 or 3,5,8)",
    )
    parser.add_argument("--no-save", action="store_true", help="skip saving JSON and CSV reports")
    parser.add_argument("--no-db", action="store_true", help="skip inserting rows into PostgreSQL eval_runs")
    args = parser.parse_args()

    top_k_values = parse_top_k_values(args.top_k, args.sweep)

    results: list[EvalResult] = []
    if args.sweep:
        for cfg in build_sweep_configs(top_k_values):
            r = run_evaluation(**cfg)
            results.append(r)
            print_per_question(r)
    else:
        modes = ["semantic", "hybrid"] if args.mode == "compare" else [args.mode]
        for k in top_k_values:
            for mode in modes:
                r = run_evaluation(search_mode=mode, top_k=k)
                results.append(r)
                print_per_question(r)

    print_summary_table(results)

    if not args.no_save:
        report_path = save_report(results)
        csv_path = export_results_csv(results)
        print(f"\nJSON report saved: {report_path}")
        print(f"CSV report saved:  {csv_path}")

    if not args.no_db:
        inserted = save_eval_runs_to_db(results)
        if inserted:
            print(f"Inserted {inserted} aggregate run(s) into PostgreSQL eval_runs.")

    if len(results) == 2 and not args.sweep:
        _print_delta(results[0], results[1])


def _print_delta(baseline: EvalResult, improved: EvalResult) -> None:
    metrics = [
        "context_precision",
        "context_recall",
        "faithfulness",
        "answer_relevancy",
        "unsupported_claim_rate",
    ]
    print(f"\nDelta  ({improved.search_mode} vs {baseline.search_mode})")
    print("-" * 50)
    for m in metrics:
        b = getattr(baseline, m) or 0.0
        i = getattr(improved, m) or 0.0
        delta = i - b
        sign = "+" if delta >= 0 else ""
        print(f"  {m:<24}  {b:.4f}  ->  {i:.4f}  ({sign}{delta:.4f})")


if __name__ == "__main__":
    main()
