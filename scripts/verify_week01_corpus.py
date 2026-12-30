"""
Week 01 Hybrid Corpus & Access Boundary Verification Script (v2.0)
Enterprise Intelligent Knowledge Assistant Using RAG, Transformers and Agentic AI
Author: Yash Suresh Chaudhari (2505102310003)

Usage:
    python scripts/verify_week01_corpus.py --mode baseline   # Verifies 12 bundled docs + 8 catalog entries + 45 QAs
    python scripts/verify_week01_corpus.py --mode full       # Verifies all 20 local docs after running fetch script
"""
import argparse, csv, json, hashlib, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if (ROOT / "data" / "permitted_corpus").exists():
    SYN_DIR = ROOT / "data" / "permitted_corpus" / "synthetic_controlled"
    PUB_DIR = ROOT / "data" / "permitted_corpus" / "public_reference"
    MANIFEST_CSV = ROOT / "data" / "manifest" / "document_inventory.csv"
    POLICY_JSON = ROOT / "data" / "manifest" / "access_boundary_policy.json"
    GOLDEN_JSON = ROOT / "data" / "eval" / "golden_questions.json"
else:
    SYN_DIR = ROOT / "corpus" / "synthetic_controlled"
    PUB_DIR = ROOT / "corpus" / "public_reference"
    MANIFEST_CSV = ROOT / "manifest" / "document_inventory.csv"
    POLICY_JSON = ROOT / "manifest" / "access_boundary_policy.json"
    GOLDEN_JSON = ROOT / "eval" / "golden_questions.json"

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def extract_text_basic(path: Path) -> tuple[str, list[int]]:
    ext = path.suffix.lower()
    if ext in (".md", ".txt", ".csv"):
        return path.read_text(encoding="utf-8"), []
    elif ext == ".pdf":
        try:
            import pymupdf as fitz
            with fitz.open(str(path)) as doc:
                sample_pages = list(doc)[:25]
                per_page = [len((p.get_text("text") or "").strip()) for p in sample_pages]
                text = "\n".join((p.get_text("text") or "") for p in sample_pages)
                return text, per_page
        except ImportError:
            return "", []
    elif ext == ".docx":
        try:
            import docx
            d = docx.Document(str(path))
            parts = [p.text for p in d.paragraphs]
            for t in d.tables:
                for row in t.rows:
                    parts.append(" ".join(c.text for c in row.cells))
            return "\n".join(parts), []
        except ImportError:
            return "", []
    return "", []

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["baseline", "full"], default="baseline")
    args = parser.parse_args()

    errors = []
    checks = 0
    policy = json.loads(POLICY_JSON.read_text(encoding="utf-8"))
    with MANIFEST_CSV.open("r", encoding="utf-8") as f:
        inventory = list(csv.DictReader(f))
    golden = json.loads(GOLDEN_JSON.read_text(encoding="utf-8"))["questions"]

    allowed_exts = set(policy["supported_formats"].keys())
    blocked_exts = set(policy["blocked_extensions"])
    prefix_scope = policy["prefix_to_scope"]
    regex_map = policy["enforcement_contract"]["secret_pii_regex_patterns"]
    min_chars = policy["supported_formats"][".pdf"]["min_chars_per_page"]

    inv_ids = set()
    seen_hashes = set()
    local_verified = 0
    catalog_verified = 0

    for row in inventory:
        doc_id = row["doc_id"]
        inv_ids.add(doc_id)
        is_syn = row["source_type"] == "Controlled Synthetic"
        fpath = (SYN_DIR if is_syn else PUB_DIR) / row["filename"]

        # Format allowlist & denylist check (all 20 docs)
        checks += 1
        ext = Path(row["filename"]).suffix.lower()
        if ext not in allowed_exts or ext in blocked_exts:
            errors.append(f"{doc_id}: unsupported/blocked extension {ext}")

        # Prefix -> RBAC access_scope alignment (all 20 docs)
        checks += 1
        matched_scope = None
        for pfx, scp in prefix_scope.items():
            if row["filename"].startswith(pfx):
                matched_scope = scp
                break
        if matched_scope != row["access_scope"]:
            errors.append(f"{doc_id}: prefix scope '{matched_scope}' != manifest '{row['access_scope']}'")

        # If public reference and baseline mode (not yet fetched locally), validate URL & license metadata
        if not is_syn and args.mode == "baseline" and not fpath.exists():
            checks += 1
            if not row["source_url"].startswith("https://") or not row["license"]:
                errors.append(f"{doc_id}: missing valid https source_url or license")
            else:
                catalog_verified += 1
            continue

        # Binary & content checks for all local files (all 12 in baseline; all 20 in full)
        checks += 1
        if not fpath.exists() or fpath.stat().st_size == 0:
            errors.append(f"{doc_id}: missing or empty local file {fpath}")
            continue

        checks += 1
        digest = sha256_file(fpath)
        if row["sha256"] != "PENDING_LOCAL_FETCH" and digest != row["sha256"]:
            errors.append(f"{doc_id}: SHA-256 mismatch!")
        if digest in seen_hashes:
            errors.append(f"{doc_id}: duplicate SHA-256 hash detected!")
        seen_hashes.add(digest)

        checks += 1
        text, page_lens = extract_text_basic(fpath)
        if ext == ".pdf" and page_lens:
            # For real-world PDFs with graphic covers, check average chars across pages rather than failing on a cover page
            if is_syn:
                low_pages = [i + 1 for i, n in enumerate(page_lens) if n < min_chars]
                if low_pages:
                    errors.append(f"{doc_id}: low-text PDF pages: {low_pages}")
            else:
                if sum(1 for n in page_lens if n >= min_chars) < max(1, len(page_lens) // 2):
                    errors.append(f"{doc_id}: majority of sampled PDF pages appear scanned/low-text")
        if is_syn:
            for pat_name, pat in regex_map.items():
                if re.search(pat, text):
                    errors.append(f"{doc_id}: regex hit for '{pat_name}'")
        local_verified += 1

    # Golden QA schema & linkage check (all 45 Qs)
    checks += 1
    seen_qids = set()
    for q in golden:
        if q["question_id"] in seen_qids:
            errors.append(f"Duplicate question_id: {q['question_id']}")
        seen_qids.add(q["question_id"])
        for sid in q["source_doc_ids"]:
            if sid not in inv_ids:
                errors.append(f"{q['question_id']}: unknown source_doc_id '{sid}'")
        if q["expected_behavior"] == "abstain_not_found" and q["source_doc_ids"]:
            errors.append(f"{q['question_id']}: abstain question must have empty source_doc_ids")

    print("=" * 68)
    print(f"WEEK 01 HYBRID CORPUS VERIFICATION REPORT (MODE: {args.mode.upper()})")
    print("=" * 68)
    print(f"Total manifest documents  : {len(inventory)} (12 Synthetic + 8 Real Public Ref)")
    print(f"Locally verified binaries : {local_verified}")
    print(f"Verified catalog entries  : {catalog_verified}")
    print(f"Golden QA questions       : {len(golden)}")
    print(f"Unique SHA-256 hashes     : {len(seen_hashes)}")
    print(f"Total automated checks    : {checks}")
    if errors:
        print(f"STATUS                    : FAIL ({len(errors)} issues)")
        for e in errors:
            print(f"  [FAIL] {e}")
        return 1
    print("STATUS                    : PASS (0 errors, 0 secret/PII hits, 0 duplicates)")
    print("=" * 68)
    return 0

if __name__ == "__main__":
    sys.exit(main())
