"""
Permitted enterprise corpus inventory, upload boundary enforcement,
secret/PII regex filtering, and RBAC visibility helpers.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from app.access.rbac import (
    ACCESS_LEVELS,
    ROLE_POLICIES,
    infer_document_metadata,
)
from app.ingestion.loaders import SUPPORTED_EXTENSIONS, load_document

DEFAULT_INVENTORY_PATH = Path("data/corpus_inventory.json")
DEFAULT_SAMPLE_DOCS_DIR = Path("data/sample_docs")
DEFAULT_PACK_DIR = Path("data/permitted_corpus")
DEFAULT_MANIFEST_CSV = Path("data/manifest/document_inventory.csv")
DEFAULT_EXCLUSION_CSV = Path("data/manifest/exclusion_log.csv")
DEFAULT_POLICY_JSON = Path("data/manifest/access_boundary_policy.json")
DEFAULT_GOLDEN_JSON = Path("data/eval/golden_questions.json")

MAX_UPLOAD_BYTES = 50 * 1024 * 1024
ALLOWED_MIME_PREFIXES = (
    "text/",
    "application/csv",
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml",
)


def load_corpus_inventory(inventory_path: str | Path = DEFAULT_INVENTORY_PATH) -> dict[str, Any]:
    """Load the starter corpus inventory JSON specification."""
    return json.loads(Path(inventory_path).read_text(encoding="utf-8"))


def load_boundary_policy(policy_path: str | Path = DEFAULT_POLICY_JSON) -> dict[str, Any]:
    """Load the enterprise format, prefix, role-matrix, and regex gate policy."""
    return json.loads(Path(policy_path).read_text(encoding="utf-8"))


def load_exclusion_log(exclusion_path: str | Path = DEFAULT_EXCLUSION_CSV) -> list[dict[str, str]]:
    """Load excluded/blocked sample artifact classifications."""
    with Path(exclusion_path).open("r", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def resolve_permitted_roles(department: str, access_level: str) -> list[str]:
    """Return every RBAC role name permitted to read `(department, access_level)`."""
    required_level = ACCESS_LEVELS.get(access_level, ACCESS_LEVELS["restricted"])
    allowed: list[str] = []
    for role_name, policy in ROLE_POLICIES.items():
        dept_ok = "all" in policy.departments or department in policy.departments
        level_ok = policy.max_access_level >= required_level
        if dept_ok and level_ok:
            allowed.append(role_name)
    return allowed


def scan_forbidden_content(
    text: str,
    policy_path: str | Path = DEFAULT_POLICY_JSON,
) -> list[str]:
    """Scan extracted document text for forbidden secrets or Indian/API PII patterns."""
    policy = load_boundary_policy(policy_path)
    patterns = policy.get("enforcement_contract", {}).get("secret_pii_regex_patterns", {})
    hits: list[str] = []
    for pattern_name, pattern in patterns.items():
        if re.search(pattern, text):
            hits.append(pattern_name)
    return hits


def validate_upload_boundary(
    filename: str,
    content_type: str | None = None,
    size_bytes: int = 0,
    policy_path: str | Path | None = None,
) -> tuple[bool, str]:
    """
    Validate file extension (allowlist + policy denylist), size bounds, and MIME prefix.
    Returns `(is_valid, reason)`.
    """
    if not filename or not filename.strip():
        return False, "Filename must not be empty."

    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        return False, f"Unsupported document format '{suffix}'. Allowed: {sorted(SUPPORTED_EXTENSIONS)}"

    max_bytes = MAX_UPLOAD_BYTES
    if policy_path and Path(policy_path).exists():
        policy = load_boundary_policy(policy_path)
        if suffix in set(policy.get("blocked_extensions", [])):
            return False, f"Blocked document format '{suffix}'."
        fmt_cfg = policy.get("supported_formats", {}).get(suffix)
        if fmt_cfg and "max_mb" in fmt_cfg:
            max_bytes = int(fmt_cfg["max_mb"]) * 1024 * 1024

    if size_bytes < 0 or size_bytes > max_bytes:
        limit_mb = max_bytes // (1024 * 1024)
        return False, f"File size {size_bytes} bytes exceeds {limit_mb} MB limit."

    if content_type is not None:
        if not any(content_type.startswith(prefix) for prefix in ALLOWED_MIME_PREFIXES):
            return False, f"Unsupported MIME type '{content_type}'."

    return True, "Permitted format and boundary check passed."


def filter_authorized_documents(
    inventory_docs: list[dict[str, Any]],
    role: str,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Partition inventoried documents into `(permitted, excluded)` lists for `role`."""
    policy = ROLE_POLICIES.get(role, ROLE_POLICIES["anonymous"])
    permitted: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []

    for doc in inventory_docs:
        dept = str(doc.get("department") or doc.get("dept_tag") or "general")
        level_str = str(doc.get("access_level") or doc.get("access_scope") or "internal")
        level_val = ACCESS_LEVELS.get(level_str, ACCESS_LEVELS["restricted"])

        dept_ok = "all" in policy.departments or dept in policy.departments
        level_ok = policy.max_access_level >= level_val
        if dept_ok and level_ok:
            permitted.append(doc)
        else:
            excluded.append(doc)

    return permitted, excluded


def _sha256_hex(raw_bytes: bytes) -> str:
    return hashlib.sha256(raw_bytes).hexdigest()


def build_live_inventory(
    sample_docs_dir: str | Path = DEFAULT_SAMPLE_DOCS_DIR,
    inventory_path: str | Path = DEFAULT_INVENTORY_PATH,
) -> list[dict[str, Any]]:
    """Reconcile starter sample_docs directory with declared owner/version metadata."""
    spec = load_corpus_inventory(inventory_path)
    meta_by_source = {
        item["source"]: item for item in spec.get("permitted_documents", [])
    }

    records: list[dict[str, Any]] = []
    root = Path(sample_docs_dir)
    for file_path in sorted(root.iterdir()):
        if not file_path.is_file() or file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        raw_bytes = file_path.read_bytes()
        sha_hex = _sha256_hex(raw_bytes)
        rbac = infer_document_metadata(file_path.name)
        extracted = load_document(file_path)
        declared = meta_by_source.get(file_path.name, {})

        records.append(
            {
                "source": file_path.name,
                "title": declared.get("title", file_path.stem),
                "owner": declared.get("owner", "Unassigned"),
                "format": file_path.suffix.lower().lstrip("."),
                "version": declared.get("version", "1.0"),
                "department": rbac["department"],
                "access_level": rbac["access_level"],
                "permitted_roles": resolve_permitted_roles(
                    rbac["department"], rbac["access_level"]
                ),
                "sha256_prefix": sha_hex[:12],
                "sha256": sha_hex,
                "size_bytes": len(raw_bytes),
                "extracted_docs_count": len(extracted),
                "content_types": sorted(
                    {str(d.metadata.get("content_type", "text")) for d in extracted}
                ),
            }
        )

    return records


def build_pack_inventory(
    corpus_dir: str | Path = DEFAULT_PACK_DIR,
    manifest_csv: str | Path = DEFAULT_MANIFEST_CSV,
    policy_json: str | Path = DEFAULT_POLICY_JSON,
) -> list[dict[str, Any]]:
    """
    Reconcile the full Week 01 Hybrid Corpus (`synthetic_controlled/` + `public_reference/`)
    with `document_inventory.csv`, live SHA-256 verification, prefix RBAC rules,
    loader extraction, and secret/PII scans.
    """
    with Path(manifest_csv).open("r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    records: list[dict[str, Any]] = []
    root = Path(corpus_dir)
    for row in rows:
        is_syn = row.get("source_type", "Controlled Synthetic") == "Controlled Synthetic"
        sub_dir = root / ("synthetic_controlled" if is_syn else "public_reference")
        file_path = sub_dir / row["filename"]
        if not file_path.exists() and (root / row["filename"]).exists():
            file_path = root / row["filename"]

        rbac = infer_document_metadata(row["filename"])
        local_exists = file_path.exists() and file_path.is_file()

        if local_exists:
            raw_bytes = file_path.read_bytes()
            sha_hex = _sha256_hex(raw_bytes)
            extracted = load_document(file_path)
            combined_text = "\n".join(d.text for d in extracted)
            forbidden_hits = scan_forbidden_content(combined_text, policy_json) if is_syn else []
            size_bytes = len(raw_bytes)
            extracted_count = len(extracted)
        else:
            sha_hex = row.get("sha256", "PENDING_LOCAL_FETCH")
            forbidden_hits = []
            size_bytes = 0
            extracted_count = 0

        records.append(
            {
                "doc_id": row["doc_id"],
                "source": row["filename"],
                "title": row["title"],
                "owner": f"{row['owner']} ({row['department']})",
                "source_type": row.get("source_type", "Controlled Synthetic"),
                "fetch_status": row.get("fetch_status", "Included (Bundled)"),
                "source_url": row.get("source_url", ""),
                "license": row.get("license", ""),
                "format": row["format"].lstrip("."),
                "version": row["version"],
                "status": row["status"],
                "department": rbac["department"],
                "access_level": rbac["access_level"],
                "sha256": sha_hex,
                "manifest_sha256": row["sha256"],
                "size_bytes": size_bytes,
                "extracted_docs_count": extracted_count,
                "forbidden_hits": forbidden_hits,
                "local_exists": local_exists,
            }
        )
    return records
