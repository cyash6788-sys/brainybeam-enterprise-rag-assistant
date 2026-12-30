---
doc_id: DOC-007
title: API & RAG Service Deployment Runbook
version: 3.1
owner: Siddharth Rao
department: Platform Engineering
access_scope: internal
status: Active
effective_date: 2026-06-01
provenance: synthetic_permitted_corpus
---

# API & RAG Service Deployment Runbook

## 1. Purpose
Standardizes production deployments for FastAPI microservices, Streamlit UI containers, and PostgreSQL/`pgvector` schema migrations using GitHub Actions and Docker Compose.

## 2. Release Cadence & Approval Gates
- Standard production release windows: **Tuesday and Thursday, 20:00 to 22:00 IST**.
- Emergency hotfixes require written approval from the **Platform Lead** and **Duty SRE** (plus InfoSec if touching RBAC or auth middleware).
- Direct pushes to `main` are blocked; every change requires a reviewed pull request with passing `pytest`, lint, and secret-scan checks.

## 3. Deployment Stages
1. **Pre-flight Backup:** Trigger automated PostgreSQL snapshot (`pg_dump`) and confirm restore checksum.
2. **Migration Check:** Run `alembic upgrade head` in staging against anonymized mirror data; verify backward-compatibility for zero-downtime rollout.
3. **Canary Deployment:** Route **10%** of traffic to the new container image for 15 minutes; monitor p95 latency (<1.8 s for retrieval API), 5xx error rate (<0.5%), and DB connection pool utilization (<75%).
4. **Full Rollout:** Promote to 100% traffic and run automated smoke tests (JWT login, `/health`, RBAC negative retrieval test).
5. **Post-Deploy Verification:** Confirm evaluation dashboard metrics remain green for 30 minutes before closing the release ticket.

## 4. Rollback SLA & Trigger Criteria
- **Rollback SLA:** Service must be restored to the previous stable image tag within **15 minutes** of trigger declaration.
- **Auto-Trigger Thresholds:**
  - HTTP 5xx rate exceeds **2%** for 3 consecutive minutes.
  - p95 API latency exceeds **4.0 seconds** for 5 consecutive minutes.
  - Any RBAC boundary test fails (unauthorized chunk leakage = immediate **SEV-1** halt and rollback).

## 5. Secrets Handling
Secrets (database passwords, JWT signing keys, LLM API keys) must never reside in Git repositories, Dockerfiles, or uploaded RAG corpus documents. Inject runtime secrets exclusively via the approved vault or CI environment secrets.
