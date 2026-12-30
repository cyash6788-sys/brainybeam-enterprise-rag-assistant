"""
Document loaders.

PDF loading uses PyMuPDF (`fitz`) for primary page-by-page text extraction and
document metadata capture, with `pdfplumber` strictly as a secondary pass for
extracting structured tables as intact Markdown chunks (`content_type="table"`).

Per page, two extraction passes run:
  1. Primary text pass (PyMuPDF)  — page text and PDF metadata (title, author,
     subject, page_count, creation_date, 1-indexed page), excluding table boxes
  2. Secondary table pass (pdfplumber) — each table converted to markdown,
     returned as a separate chunk with content_type="table"

Each table chunk carries content_type="table" in metadata so the chunker
keeps it intact (tables must not be split mid-row).
"""
import csv
import re
from pathlib import Path
from statistics import median

try:
    import pymupdf as fitz
except ImportError:  # pragma: no cover
    import fitz

import pdfplumber

from app.access.rbac import infer_document_metadata
from app.ingestion.models import SourceDocument


SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf", ".docx", ".csv"}
MAX_CSV_ROWS = 10_000


def load_document(path: str | Path) -> list[SourceDocument]:
    file_path = Path(path)
    suffix = file_path.suffix.lower()

    if suffix == ".pdf":
        return _load_pdf(file_path)
    if suffix == ".docx":
        return _load_docx(file_path)
    if suffix == ".csv":
        return _load_csv(file_path)
    if suffix in {".txt", ".md"}:
        return _load_text(file_path)

    raise ValueError(f"Unsupported document type: {suffix}")


def load_directory(directory: str | Path) -> list[SourceDocument]:
    root = Path(directory)
    documents: list[SourceDocument] = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            documents.extend(load_document(path))
    return documents


_HEADER_META_KEYS = {
    "doc_id",
    "title",
    "version",
    "owner",
    "status",
    "effective_date",
    "provenance",
}
_TXT_HEADING_RE = re.compile(r"^\d+\.\s+[A-Z][A-Z0-9 &/\-(),.:]+$")
_MD_HEADING_RE = re.compile(r"^(#{1,4})\s+(.+?)\s*$")


def _extract_frontmatter_and_headers(text: str, suffix: str) -> tuple[dict[str, str], str]:
    """Extract safe document metadata from YAML frontmatter (.md) or KEY: VALUE lines (.txt)."""
    meta: dict[str, str] = {}
    lines = text.splitlines()

    if suffix == ".md" and len(lines) >= 3 and lines[0].strip() == "---":
        end_idx = None
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                end_idx = i
                break
        if end_idx is not None:
            for raw in lines[1:end_idx]:
                if ":" in raw:
                    key, val = raw.split(":", 1)
                    norm_key = key.strip().lower().replace(" ", "_")
                    if norm_key in _HEADER_META_KEYS and val.strip():
                        meta[norm_key] = val.strip().strip('"').strip("'")
            return meta, "\n".join(lines[end_idx + 1 :]).lstrip()

    if suffix == ".txt":
        for raw in lines[:12]:
            stripped = raw.strip()
            if not stripped:
                break
            if ":" in stripped:
                key, val = stripped.split(":", 1)
                norm_key = key.strip().lower().replace(" ", "_")
                if norm_key == "document_id":
                    norm_key = "doc_id"
                if norm_key in _HEADER_META_KEYS and val.strip():
                    meta[norm_key] = val.strip()

    return meta, text


def _extract_headings_from_text(text: str, suffix: str) -> list[str]:
    """Collect markdown headings (.md) or numbered uppercase section headings (.txt)."""
    headings: list[str] = []
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped:
            continue
        m_md = _MD_HEADING_RE.match(stripped)
        if m_md:
            headings.append(m_md.group(2).strip())
            continue
        if suffix == ".txt" and _TXT_HEADING_RE.match(stripped) and len(stripped) <= 90:
            headings.append(stripped)
    return headings


_MD_TABLE_SEP_RE = re.compile(r"^\|\s*[-:|\s]+\|\s*$")
_DELIM_TOKEN_RE = re.compile(r"^(?:\|+|[-:=]+|#{1,6}|•)$")


def _split_markdown_tables(text: str) -> tuple[str, list[str]]:
    """
    Separate contiguous Markdown pipe-table blocks (header + separator + rows)
    from narrative prose so tables are preserved as atomic chunks without duplication.
    """
    lines = text.splitlines()
    narrative: list[str] = []
    tables: list[str] = []
    i = 0
    while i < len(lines):
        if (
            i + 1 < len(lines)
            and lines[i].lstrip().startswith("|")
            and _MD_TABLE_SEP_RE.match(lines[i + 1].strip())
        ):
            tbl_lines = [lines[i].strip(), lines[i + 1].strip()]
            i += 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            tables.append("\n".join(tbl_lines))
            continue
        narrative.append(lines[i])
        i += 1
    return "\n".join(narrative), tables


def _count_clean_words(text: str) -> int:
    """Count content words while excluding pure Markdown structural delimiters."""
    return sum(1 for tok in text.split() if not _DELIM_TOKEN_RE.match(tok))


def _metrics_meta(text: str, headings: list[str]) -> dict:
    return {
        "headings": headings,
        "word_count": _count_clean_words(text),
        "char_count": len(text),
    }


def _load_text(path: Path) -> list[SourceDocument]:
    raw_text = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()
    doc_meta, body_text = _extract_frontmatter_and_headers(raw_text, suffix)
    rbac_meta = infer_document_metadata(path.name)
    base_meta = {
        "source": path.name,
        "path": str(path),
        "file_type": suffix.lstrip("."),
        "page": 1,
        "page_count": 1,
        **doc_meta,
        **rbac_meta,
    }

    documents: list[SourceDocument] = []
    if suffix == ".md":
        narrative_body, md_tables = _split_markdown_tables(body_text)
        narrative_full, _ = _split_markdown_tables(raw_text)
        headings = _extract_headings_from_text(narrative_body, suffix)
        for table_index, tbl_md in enumerate(md_tables, start=1):
            header_line = tbl_md.splitlines()[0]
            tbl_headers = [c.strip() for c in header_line.strip("|").split("|") if c.strip()]
            documents.append(
                SourceDocument(
                    text=tbl_md,
                    metadata={
                        **base_meta,
                        "content_type": "table",
                        "table_index": table_index,
                        **_metrics_meta(tbl_md, tbl_headers),
                    },
                )
            )
        if narrative_full.strip():
            documents.append(
                SourceDocument(
                    text=narrative_full,
                    metadata={
                        **base_meta,
                        "content_type": "text",
                        "table_count": len(md_tables),
                        **_metrics_meta(narrative_full, headings),
                    },
                )
            )
        return documents

    headings = _extract_headings_from_text(body_text, suffix)
    return [
        SourceDocument(
            text=raw_text,
            metadata={
                **base_meta,
                "content_type": "text",
                **_metrics_meta(raw_text, headings),
            },
        )
    ]


def _load_csv(path: Path) -> list[SourceDocument]:
    """
    Serialize a controlled CSV table into an intact Markdown table chunk
    capped at MAX_CSV_ROWS per enterprise policy.
    """
    with path.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh))

    if len(rows) > MAX_CSV_ROWS + 1:
        raise ValueError(f"CSV {path.name} exceeds {MAX_CSV_ROWS} row policy limit.")

    md = _table_to_markdown(rows)
    if not md:
        return []

    headers = [cell.strip() for cell in rows[0] if cell.strip()] if rows else []
    return [
        SourceDocument(
            text=md,
            metadata={
                "source": path.name,
                "path": str(path),
                "file_type": "csv",
                "content_type": "table",
                "page": 1,
                "page_count": 1,
                "row_count": max(0, len(rows) - 1),
                "column_count": len(headers),
                **_metrics_meta(md, headers),
                **infer_document_metadata(path.name),
            },
        )
    ]


def _load_pdf(path: Path) -> list[SourceDocument]:
    """
    Extract text, metadata, and tables from each PDF page.

    Primary pass (PyMuPDF / fitz):
      - Captures PDF metadata: title, author, subject, page_count, creation_date.
      - Extracts page-by-page text with 1-indexed page numbers.
    Secondary pass (pdfplumber):
      - Extracts structured tables as intact Markdown chunks (content_type="table").
    """
    rbac_meta = infer_document_metadata(path.name)
    documents: list[SourceDocument] = []

    with fitz.open(str(path)) as fitz_doc, pdfplumber.open(str(path)) as plumber_pdf:
        raw_meta = fitz_doc.metadata or {}
        page_count = len(fitz_doc)
        body_font_size = _estimate_body_font_size(fitz_doc)
        doc_meta = {
            "title": (raw_meta.get("title") or "").strip(),
            "author": (raw_meta.get("author") or "").strip(),
            "subject": (raw_meta.get("subject") or "").strip(),
            "creation_date": (raw_meta.get("creationDate") or "").strip(),
            "page_count": page_count,
        }

        for page_number, fitz_page in enumerate(fitz_doc, start=1):
            base_meta = {
                "source": path.name,
                "path": str(path),
                "file_type": "pdf",
                "page": page_number,
                **doc_meta,
                **rbac_meta,
            }

            plumber_page = (
                plumber_pdf.pages[page_number - 1]
                if page_number - 1 < len(plumber_pdf.pages)
                else None
            )

            # ── secondary pass: structured table extraction (pdfplumber) ──────
            table_bboxes: list[tuple[float, float, float, float]] = []
            if plumber_page is not None:
                found_tables = plumber_page.find_tables() or []
                table_bboxes = [t.bbox for t in found_tables]
                tables = plumber_page.extract_tables() or []
                for table_index, raw_table in enumerate(tables, start=1):
                    md = _table_to_markdown(raw_table)
                    if md:
                        tbl_headers = [
                            str(cell).strip()
                            for cell in (raw_table[0] if raw_table else [])
                            if cell is not None and str(cell).strip()
                        ]
                        documents.append(
                            SourceDocument(
                                text=md,
                                metadata={
                                    **base_meta,
                                    "content_type": "table",
                                    "table_index": table_index,
                                    **_metrics_meta(md, tbl_headers),
                                },
                            )
                        )

            # ── primary pass: heading-aware page text extraction (PyMuPDF) ────
            text, page_headings = _extract_fitz_text_outside_tables(
                fitz_page, table_bboxes, body_font_size
            )
            if text.strip():
                documents.append(
                    SourceDocument(
                        text=text,
                        metadata={
                            **base_meta,
                            "content_type": "text",
                            **_metrics_meta(text, page_headings),
                        },
                    )
                )

    return documents


def _load_docx(path: Path) -> list[SourceDocument]:
    """
    Extract text, core properties, and tables from a Word document (.docx).

    Captures title, author, and paragraph_count from core properties and body.
    Walks paragraphs and tables in document order, emitting each table as an
    intact markdown chunk (content_type="table").
    """
    import docx as _docx

    doc = _docx.Document(str(path))
    core = doc.core_properties
    rbac_meta = infer_document_metadata(path.name)
    base_meta = {
        "source": path.name,
        "path": str(path),
        "file_type": "docx",
        "title": (core.title or "").strip(),
        "author": (core.author or "").strip(),
        "paragraph_count": len(doc.paragraphs),
        "page": 1,
        "page_count": 1,
        **rbac_meta,
    }

    documents: list[SourceDocument] = []
    text_blocks: list[str] = []
    headings: list[str] = []
    table_index = 0

    # Walk top-level body elements in document order
    for element in doc.element.body:
        tag = element.tag.split("}")[-1] if "}" in element.tag else element.tag

        if tag == "p":
            para = _docx.text.paragraph.Paragraph(element, doc)
            text = para.text.strip()
            if not text:
                continue
            style = para.style.name if para.style else ""
            styled_runs = [r for r in para.runs if r.text.strip()]
            max_run_pt = max(
                (r.font.size.pt for r in styled_runs if r.font.size is not None),
                default=0.0,
            )
            all_bold = bool(styled_runs) and all(bool(r.bold) for r in styled_runs)

            if (
                style == "Title"
                or "Heading 1" in style
                or (
                    style == "Normal"
                    and all_bold
                    and max_run_pt >= 14.0
                    and "|" not in text
                    and len(text) <= 120
                )
            ):
                text_blocks.append(f"# {text}")
                headings.append(text)
                if not base_meta["title"] and max_run_pt >= 14.0:
                    base_meta["title"] = text
            elif "Heading 2" in style:
                text_blocks.append(f"## {text}")
                headings.append(text)
            elif "Heading 3" in style:
                text_blocks.append(f"### {text}")
                headings.append(text)
            elif "Heading 4" in style:
                text_blocks.append(f"#### {text}")
                headings.append(text)
            else:
                text_blocks.append(text)

        elif tag == "tbl":
            table_index += 1
            tbl = _docx.table.Table(element, doc)
            raw_rows = [
                [cell.text.strip() for cell in row.cells]
                for row in tbl.rows
            ]
            raw_rows = _dedup_merged_cells(raw_rows)
            md = _table_to_markdown(raw_rows)
            if md:
                tbl_headers = [c.strip() for c in (raw_rows[0] if raw_rows else []) if c.strip()]
                documents.append(
                    SourceDocument(
                        text=md,
                        metadata={
                            **base_meta,
                            "content_type": "table",
                            "table_index": table_index,
                            **_metrics_meta(md, tbl_headers),
                        },
                    )
                )

    full_text = "\n\n".join(text_blocks)
    if full_text.strip():
        documents.append(
            SourceDocument(
                text=full_text,
                metadata={
                    **base_meta,
                    "content_type": "text",
                    "table_count": table_index,
                    **_metrics_meta(full_text, headings),
                },
            )
        )

    return documents


def _dedup_merged_cells(rows: list[list[str]]) -> list[list[str]]:
    """
    python-docx repeats the same cell content for horizontally merged cells.
    Deduplicate by blanking out consecutive identical values in each row.
    """
    deduped = []
    for row in rows:
        new_row = []
        prev = object()  # sentinel
        for cell in row:
            new_row.append(cell if cell != prev else "")
            prev = cell
        deduped.append(new_row)
    return deduped


# ── helpers ───────────────────────────────────────────────────────────────────

def _estimate_body_font_size(fitz_doc) -> float:
    """Estimate dominant body font size across sampled PDF pages."""
    sizes: list[float] = []
    for page in list(fitz_doc)[:10]:
        for blk in page.get_text("dict").get("blocks", []):
            for ln in blk.get("lines", []):
                for sp in ln.get("spans", []):
                    txt = sp.get("text", "").strip()
                    if len(txt) >= 12:
                        sizes.append(round(float(sp.get("size", 10.0)), 1))
    return float(median(sizes)) if sizes else 10.0


def _extract_fitz_text_outside_tables(
    fitz_page,
    table_bboxes: list[tuple[float, float, float, float]],
    body_font_size: float = 10.0,
) -> tuple[str, list[str]]:
    """
    Extract page text via PyMuPDF outside table bounding boxes while promoting
    font-size / bold headings into Markdown `#` / `##` hierarchy.
    """
    lines_out: list[str] = []
    headings: list[str] = []

    for blk in fitz_page.get_text("dict").get("blocks", []):
        if blk.get("type", 0) != 0:
            continue
        for ln in blk.get("lines", []):
            spans = ln.get("spans", [])
            kept_texts: list[str] = []
            max_size = 0.0
            any_bold = False
            for sp in spans:
                txt = sp.get("text", "")
                if not txt.strip():
                    continue
                x0, y0, x1, y1 = sp.get("bbox", (0.0, 0.0, 0.0, 0.0))
                cx = (x0 + x1) / 2.0
                cy = (y0 + y1) / 2.0
                if table_bboxes and _point_in_any_bbox(cx, cy, table_bboxes):
                    continue
                kept_texts.append(txt)
                max_size = max(max_size, float(sp.get("size", 0.0)))
                if int(sp.get("flags", 0)) & 16:
                    any_bold = True

            line_text = " ".join(t.strip() for t in kept_texts).strip()
            line_text = re.sub(r"\s{2,}", " ", line_text)
            if not line_text:
                continue

            is_banner = (
                "|" in line_text
                or line_text.lower().startswith("page ")
                or line_text.lower().startswith("synthetic demonstration")
                or len(line_text) < 3
            )
            if not is_banner and max_size >= body_font_size + 4.5 and len(line_text) <= 120:
                lines_out.append(f"# {line_text}")
                headings.append(line_text)
            elif (
                not is_banner
                and (
                    max_size >= body_font_size + 1.5
                    or (any_bold and max_size >= body_font_size + 0.5)
                )
                and len(line_text) <= 100
                and not line_text.endswith(".")
            ):
                lines_out.append(f"## {line_text}")
                headings.append(line_text)
            else:
                lines_out.append(line_text)

    return "\n".join(lines_out), headings


def _point_in_any_bbox(
    x: float,
    y: float,
    bboxes: list[tuple[float, float, float, float]],
) -> bool:
    for x0, top, x1, bottom in bboxes:
        if x0 <= x <= x1 and top <= y <= bottom:
            return True
    return False


def _table_to_markdown(raw_table: list[list[str | None]]) -> str:
    """
    Convert a raw table (list of rows, each a list of cell strings)
    into a GitHub-flavoured markdown table.
    """
    if not raw_table or not raw_table[0]:
        return ""

    cleaned = []
    for row in raw_table:
        cleaned.append([str(cell).strip() if cell is not None else "" for cell in row])

    cleaned = [row for row in cleaned if any(cell for cell in row)]
    if not cleaned:
        return ""

    col_count = max(len(row) for row in cleaned)
    padded = [row + [""] * (col_count - len(row)) for row in cleaned]

    header = "| " + " | ".join(padded[0]) + " |"
    separator = "| " + " | ".join(["---"] * col_count) + " |"
    body_rows = ["| " + " | ".join(row) + " |" for row in padded[1:]]

    return "\n".join([header, separator] + body_rows)


def _inside_any_table(obj: dict, tables) -> bool:
    """Return True if a PDF character object falls inside any table bounding box."""
    x, y = obj.get("x0", 0), obj.get("top", 0)
    for table in tables:
        bbox = table.bbox
        if bbox[0] <= x <= bbox[2] and bbox[1] <= y <= bbox[3]:
            return True
    return False
