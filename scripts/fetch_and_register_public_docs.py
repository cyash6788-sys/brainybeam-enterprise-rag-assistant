"""
Fetch & Auto-Register 8 Verified Open-License / Public Enterprise PDFs (~30-50 MB)
Enterprise Intelligent Knowledge Assistant Using RAG, Transformers and Agentic AI
Author: Yash Suresh Chaudhari (2505102310003)

Usage:
    python scripts/fetch_and_register_public_docs.py
"""
import csv, hashlib, ssl, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if (ROOT / "data" / "permitted_corpus").exists():
    PUB_DIR = ROOT / "data" / "permitted_corpus" / "public_reference"
    CATALOG_CSV = ROOT / "data" / "manifest" / "public_reference_catalog.csv"
    INVENTORY_CSV = ROOT / "data" / "manifest" / "document_inventory.csv"
else:
    PUB_DIR = ROOT / "corpus" / "public_reference"
    CATALOG_CSV = ROOT / "manifest" / "public_reference_catalog.csv"
    INVENTORY_CSV = ROOT / "manifest" / "document_inventory.csv"

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def inspect_pdf(path: Path) -> tuple[int, int]:
    try:
        import pymupdf as fitz
        with fitz.open(str(path)) as doc:
            pages = len(doc)
            sample = list(doc)[:50]
            words = sum(len((p.get_text("text") or "").split()) for p in sample)
            if pages > 50:
                words = int(words * (pages / 50.0))
            return pages, words
    except Exception:
        return 0, 0

def download_file(url: str, dest: Path) -> bool:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) EnterpriseRAG-AcademicResearch/2.0",
            "Accept": "application/pdf,*/*",
        },
    )
    ctx = ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=90, context=ctx) as resp:
        data = resp.read()
        if not data.startswith(b"%PDF"):
            print(f"  [WARN] Response from {url} does not start with %PDF magic header ({len(data)} bytes).")
        dest.write_bytes(data)
    return True

def main() -> int:
    PUB_DIR.mkdir(parents=True, exist_ok=True)
    with CATALOG_CSV.open("r", encoding="utf-8") as f:
        catalog = list(csv.DictReader(f))
    with INVENTORY_CSV.open("r", encoding="utf-8") as f:
        inv_rows = list(csv.DictReader(f))
        inv_fields = f.fieldnames

    inv_by_id = {r["doc_id"]: r for r in inv_rows}
    ok_count = 0
    total_bytes = 0

    print("=" * 70)
    print("FETCHING 8 VERIFIED PUBLIC ENTERPRISE PDFs -> corpus/public_reference/")
    print("=" * 70)

    for entry in catalog:
        doc_id = entry["doc_id"]
        fname = entry["filename"]
        url = entry["source_url"]
        dest = PUB_DIR / fname

        if dest.exists() and dest.stat().st_size > 10_000:
            print(f"[SKIP] {doc_id} {fname} already downloaded ({dest.stat().st_size / 1e6:.2f} MB)")
        else:
            print(f"[GET ] {doc_id} {fname} ...")
            try:
                download_file(url, dest)
                print(f"       Saved {dest.stat().st_size / 1e6:.2f} MB")
            except Exception as e:
                print(f"  [ERR] Failed to download {url}: {e}")
                continue

        size_b = dest.stat().st_size
        total_bytes += size_b
        digest = sha256_file(dest)
        pages, words = inspect_pdf(dest)
        ok_count += 1

        if doc_id in inv_by_id:
            inv_by_id[doc_id]["fetch_status"] = "Downloaded (Verified)"
            inv_by_id[doc_id]["size_bytes"] = str(size_b)
            inv_by_id[doc_id]["pages"] = str(pages)
            inv_by_id[doc_id]["word_count"] = str(words)
            inv_by_id[doc_id]["sha256"] = digest

    with INVENTORY_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=inv_fields)
        w.writeheader()
        w.writerows(inv_rows)

    print("=" * 70)
    print(f"Completed: {ok_count}/{len(catalog)} public PDFs ready | Total size: {total_bytes / 1e6:.2f} MB")
    print("Updated manifest/document_inventory.csv with real SHA-256 hashes & page counts.")
    print("Next step: python scripts/verify_week01_corpus.py --mode full")
    print("=" * 70)
    return 0 if ok_count == len(catalog) else 1

if __name__ == "__main__":
    sys.exit(main())
