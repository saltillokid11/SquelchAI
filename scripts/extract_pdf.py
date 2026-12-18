#!/usr/bin/env python3
"""
Extract text from a downloaded PDF radio manual into a structured Markdown file
with YAML frontmatter and page markers, ready for curation or RAG indexing.

Usage:
    python3 scripts/extract_pdf.py data/raw/manuals/baofeng_uv5r.pdf \
        --out data/curated/radios/baofeng_uv5r/baofeng_uv5r_manual_extracted.md \
        --radio "Baofeng UV-5R" \
        --category "radios/baofeng_uv5r"
"""

from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

try:
    from pypdf import PdfReader
except ImportError:
    print("Error: pypdf is required. Install dependencies with: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)

try:
    import yaml
except ImportError:
    print("Error: PyYAML is required. Install dependencies with: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)


def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def clean_page_text(text: str) -> str:
    lines = [line.rstrip() for line in text.splitlines()]
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract a PDF radio manual to Markdown with YAML frontmatter.")
    parser.add_argument("pdf_path", type=Path, help="Path to the input PDF file.")
    parser.add_argument("--out", type=Path, required=True, help="Output Markdown file path.")
    parser.add_argument("--radio", type=str, default="General", help="Radio model name (e.g., 'Baofeng UV-5R').")
    parser.add_argument("--category", type=str, default="radios/handhelds", help="Category path for metadata.")
    parser.add_argument("--source-url", type=str, default="local-pdf-manual", help="Origin URL of the PDF manual.")
    parser.add_argument("--status", type=str, default="draft", choices=["draft", "verified"], help="Initial frontmatter status.")
    args = parser.parse_args()

    if not args.pdf_path.exists():
        print(f"Error: PDF file not found: {args.pdf_path}", file=sys.stderr)
        return 1

    reader = PdfReader(str(args.pdf_path))
    today = datetime.date.today().isoformat()
    doc_id = f"{slugify(args.radio)}-manual-{slugify(args.pdf_path.stem)}"

    fm = {
        "id": doc_id,
        "title": f"{args.radio} — Extracted Official Manual ({args.pdf_path.name})",
        "category": args.category,
        "doc_type": "extracted_manual",
        "radio_model": args.radio,
        "status": args.status,
        "last_updated": today,
        "tags": [slugify(args.radio), "manual", "pdf-extract"],
        "sources": [
            {
                "title": f"PDF Manual: {args.pdf_path.name}",
                "url": args.source_url,
            }
        ],
    }

    sections: list[str] = [f"# {fm['title']}\n"]
    non_empty_pages = 0

    for idx, page in enumerate(reader.pages, start=1):
        raw_text = page.extract_text() or ""
        text = clean_page_text(raw_text)
        if not text:
            continue
        non_empty_pages += 1
        sections.append(f"## {args.radio} Manual — Page {idx}\n\n<!-- page {idx} -->\n\n{text}\n")

    if non_empty_pages == 0:
        print(
            "Warning: No selectable text extracted. This PDF may be a scanned image; run OCR (e.g., ocrmypdf) first.",
            file=sys.stderr,
        )
        return 2

    fm_yaml = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True).strip()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(f"---\n{fm_yaml}\n---\n\n" + "\n".join(sections), encoding="utf-8")

    print(f"Extracted {non_empty_pages}/{len(reader.pages)} pages -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
