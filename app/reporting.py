"""
Utilities for rendering structured agent reports to Word (.docx) format.
"""
from __future__ import annotations

import io
import re

import docx


_NUMBERED_RE = re.compile(r"^\d+\.\s+(.*)$")


def parse_markdown_sections(markdown_text: str) -> list[dict[str, str]]:
    """Split a Markdown report into structured {heading, body} sections."""
    sections: list[dict[str, str]] = []
    current_heading = "Overview"
    current_lines: list[str] = []

    for line in markdown_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            if current_lines:
                sections.append(
                    {
                        "heading": current_heading,
                        "body": "\n".join(current_lines).strip(),
                    }
                )
                current_lines = []
            current_heading = stripped.lstrip("#").strip() or current_heading
        else:
            current_lines.append(line)

    if current_lines:
        sections.append(
            {
                "heading": current_heading,
                "body": "\n".join(current_lines).strip(),
            }
        )
    return [s for s in sections if s["body"] or s["heading"] != "Overview"]


def build_report_docx(
    title: str,
    markdown_text: str,
    citations: list[dict] | None = None,
) -> bytes:
    """Convert a Markdown report and optional citations into a formatted .docx payload."""
    document = docx.Document()
    document.add_heading(title, level=0)

    lines = markdown_text.splitlines()
    idx = 0
    first_heading_seen = False

    while idx < len(lines):
        stripped = lines[idx].strip()
        if not stripped:
            idx += 1
            continue

        # Markdown table block
        if stripped.startswith("|") and "|" in stripped[1:]:
            table_lines: list[str] = []
            while idx < len(lines) and lines[idx].strip().startswith("|"):
                table_lines.append(lines[idx].strip())
                idx += 1
            _add_markdown_table(document, table_lines)
            continue

        # Headings
        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            heading_text = stripped.lstrip("#").strip()
            # Avoid duplicating the top-level document title if first H1 matches it
            if not first_heading_seen and level == 1 and heading_text.lower() == title.lower():
                first_heading_seen = True
                idx += 1
                continue
            first_heading_seen = True
            document.add_heading(heading_text, level=min(max(level, 1), 4))
            idx += 1
            continue

        # Bullet lists
        if stripped.startswith(("- ", "* ")):
            document.add_paragraph(stripped[2:].strip(), style="List Bullet")
            idx += 1
            continue

        # Numbered lists
        num_match = _NUMBERED_RE.match(stripped)
        if num_match:
            document.add_paragraph(num_match.group(1).strip(), style="List Number")
            idx += 1
            continue

        # Regular paragraph
        document.add_paragraph(stripped)
        idx += 1

    if citations and "traceable citations" not in markdown_text.lower():
        document.add_heading("Traceable Citations", level=2)
        for cit in citations:
            src = cit.get("source", "unknown")
            page = cit.get("page")
            page_str = f", p.{page}" if page else ""
            document.add_paragraph(f"{src}{page_str}", style="List Bullet")

    buf = io.BytesIO()
    document.save(buf)
    return buf.getvalue()


def _add_markdown_table(document: docx.Document, table_lines: list[str]) -> None:
    parsed_rows: list[list[str]] = []
    for raw in table_lines:
        cells = [c.strip() for c in raw.strip("|").split("|")]
        if cells and all(set(c) <= {"-", ":"} and c for c in cells):
            continue
        if cells:
            parsed_rows.append(cells)

    if not parsed_rows:
        return

    col_count = max(len(r) for r in parsed_rows)
    table = document.add_table(rows=len(parsed_rows), cols=col_count)
    table.style = "Table Grid"
    for r_idx, row in enumerate(parsed_rows):
        for c_idx in range(col_count):
            val = row[c_idx] if c_idx < len(row) else ""
            cell = table.cell(r_idx, c_idx)
            cell.text = val
            if r_idx == 0 and cell.paragraphs and cell.paragraphs[0].runs:
                cell.paragraphs[0].runs[0].bold = True
