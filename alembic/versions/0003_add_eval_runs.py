"""add eval_runs table for RAGAS benchmark tracking

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-08
"""
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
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
    """)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS eval_runs")
