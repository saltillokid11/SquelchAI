#!/usr/bin/env python3
"""
Validate curated Markdown documents in data/curated/ before RAG indexing.

Checks:
- Valid YAML frontmatter with required metadata fields
- Allowed status & doc_type values
- Non-empty sources list (and no leftover TODO URLs on verified docs)
- Heading structure (at least one ## heading)
- Minimum content length and no leftover stub/TODO placeholders on verified docs

Usage:
    python3 scripts/validate_docs.py
    python3 scripts/validate_docs.py --strict    # Fail even on pending/draft docs
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    print("Error: PyYAML is required. Install dependencies with: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)

REPO_ROOT = Path(__file__).resolve().parent.parent
CURATED_DIR = REPO_ROOT / "data" / "curated"

REQUIRED_FIELDS = {"id", "title", "category", "doc_type", "status", "last_updated", "sources"}
VALID_STATUSES = {"pending", "draft", "verified"}
VALID_DOC_TYPES = {"radio_profile", "rf_concept", "standard", "repeater_guide", "operations", "extracted_manual"}


def parse_markdown(path: Path) -> tuple[dict[str, Any] | None, str, str | None]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None, text, "Missing YAML frontmatter opening '---'"
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, text, "Unclosed YAML frontmatter"
    try:
        fm = yaml.safe_load(parts[1])
    except yaml.YAMLError as exc:
        return None, parts[2], f"YAML parse error: {exc}"
    if not isinstance(fm, dict):
        return None, parts[2], "YAML frontmatter must be a mapping/dictionary"
    return fm, parts[2].strip(), None


def validate_file(path: Path) -> tuple[str, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    fm, body, parse_err = parse_markdown(path)
    if parse_err or fm is None:
        return "invalid", [parse_err or "Invalid frontmatter"], warnings

    missing = sorted(REQUIRED_FIELDS - set(fm.keys()))
    if missing:
        errors.append(f"Missing required frontmatter fields: {', '.join(missing)}")

    status = str(fm.get("status", "unknown"))
    if status not in VALID_STATUSES:
        errors.append(f"Invalid status '{status}' (expected one of {sorted(VALID_STATUSES)})")

    doc_type = str(fm.get("doc_type", ""))
    if doc_type and doc_type not in VALID_DOC_TYPES:
        warnings.append(f"Unusual doc_type '{doc_type}' (recommended: {sorted(VALID_DOC_TYPES)})")

    sources = fm.get("sources")
    if not isinstance(sources, list) or len(sources) == 0:
        errors.append("Frontmatter 'sources' must be a non-empty list")
    else:
        for idx, src in enumerate(sources):
            if not isinstance(src, dict) or not src.get("title"):
                errors.append(f"sources[{idx}] must include at least a 'title'")
            url = str(src.get("url", "")) if isinstance(src, dict) else ""
            if status == "verified" and (not url or "TODO" in url or "example.com" in url):
                errors.append(f"sources[{idx}] has missing or placeholder URL on a verified doc: '{url}'")

    h2_headings = re.findall(r"^##\s+.+$", body, flags=re.MULTILINE)
    if not h2_headings:
        errors.append("Document must contain at least one '##' heading for clean RAG chunking")

    words = len(body.split())
    if status == "verified":
        if words < 150:
            errors.append(f"Verified document is too short ({words} words; expected >= 150)")
        if "STUB FILE" in body or "*TODO*" in body:
            errors.append("Verified document still contains stub or '*TODO*' placeholders")
        if "UNVERIFIED" in body:
            warnings.append("Contains 'UNVERIFIED' markers — double-check against official manual")
    elif status in {"pending", "draft"}:
        warnings.append(f"Document status is '{status}' (will be skipped during default RAG indexing)")

    return status, errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate curated Markdown documents in data/curated/.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any warnings or non-verified docs exist.")
    args = parser.parse_args()

    md_files = sorted(CURATED_DIR.rglob("*.md"))
    if not md_files:
        print(f"No Markdown files found in {CURATED_DIR.relative_to(REPO_ROOT)}.")
        print("Tip: Run 'python3 scripts/scaffold_stubs.py' to create starter stubs from sources/catalog.yaml.")
        return 0

    total_errors = 0
    total_warnings = 0
    verified_count = 0

    for md_path in md_files:
        rel = md_path.relative_to(REPO_ROOT)
        status, errors, warnings = validate_file(md_path)
        if status == "verified" and not errors:
            verified_count += 1

        if errors:
            total_errors += len(errors)
            print(f"[FAIL] ({status}) {rel}")
            for err in errors:
                print(f"   ERROR: {err}")
            for warn in warnings:
                print(f"   WARN:  {warn}")
        elif warnings:
            total_warnings += len(warnings)
            print(f"[WARN] ({status}) {rel}")
            for warn in warnings:
                print(f"   WARN:  {warn}")
        else:
            print(f"[ OK ] ({status}) {rel}")

    print("-" * 80)
    print(
        f"Checked {len(md_files)} file(s) | Verified & clean: {verified_count} | "
        f"Errors: {total_errors} | Warnings: {total_warnings}"
    )

    if total_errors > 0:
        return 1
    if args.strict and total_warnings > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
