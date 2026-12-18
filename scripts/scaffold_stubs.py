#!/usr/bin/env python3
"""
Scaffold curated Markdown stubs from sources/catalog.yaml and report collection progress.

Usage:
    python3 scripts/scaffold_stubs.py --status      # Show collection progress only
    python3 scripts/scaffold_stubs.py               # Create missing stub files
    python3 scripts/scaffold_stubs.py --overwrite   # Recreate stubs (careful!)
"""

from __future__ import annotations

import argparse
import datetime
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    print("Error: PyYAML is required. Install dependencies with: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)

REPO_ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = REPO_ROOT / "sources" / "catalog.yaml"


def load_catalog(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    entries: list[dict[str, Any]] = []
    for item in data.get("radios", []):
        item = dict(item)
        item["_section"] = "radio"
        entries.append(item)
    for item in data.get("knowledge_topics", []):
        item = dict(item)
        item["_section"] = "knowledge"
        entries.append(item)
    return entries


def extract_frontmatter_status(md_path: Path) -> str | None:
    if not md_path.exists():
        return None
    text = md_path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return "invalid_frontmatter"
    parts = text.split("---", 2)
    if len(parts) < 3:
        return "invalid_frontmatter"
    try:
        fm = yaml.safe_load(parts[1]) or {}
        return str(fm.get("status", "unknown"))
    except yaml.YAMLError:
        return "invalid_frontmatter"


def render_stub(entry: dict[str, Any]) -> str:
    today = datetime.date.today().isoformat()
    is_radio = entry["_section"] == "radio"
    doc_type = "radio_profile" if is_radio else "rf_concept"
    title = entry["title"]
    radio_model = title if is_radio else "General"
    fcc_part = entry.get("fcc_part", "General")
    manufacturer = entry.get("manufacturer")

    fm: dict[str, Any] = {
        "id": entry["id"],
        "title": title,
        "category": entry["category"],
        "doc_type": doc_type,
        "radio_model": radio_model,
    }
    if manufacturer:
        fm["manufacturer"] = manufacturer
    fm["fcc_part"] = fcc_part
    fm["status"] = "pending"
    fm["last_updated"] = today
    fm["tags"] = [entry["id"], entry["category"].split("/")[0]]
    fm["sources"] = [
        {"title": s, "url": "TODO: add verified URL accessed by scraper"}
        for s in entry.get("suggested_sources", [])
    ]

    fm_yaml = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True).strip()
    checklist = "\n".join(f"- [ ] {item}" for item in entry.get("must_cover", []))
    sources_list = "\n".join(f"- {s}" for s in entry.get("suggested_sources", []))

    if is_radio:
        body = f"""# {title}

> **STUB FILE — READY FOR RESEARCH / SCRAPER MODEL**
> Follow `docs/SCRAPER_BRIEF.md` and `data/templates/radio_profile_template.md`, then update `status: verified` in the frontmatter above and delete this notice.

## Research Checklist (Must Cover)

{checklist}

## Suggested Authoritative Sources

{sources_list}

## {title} — Overview & Legal Compliance

*TODO*

## {title} — Verified Specifications

| Specification | Value |
| --- | --- |
| Manufacturer | {manufacturer or ""} |
| FCC Certification | {fcc_part} |
| FCC ID | TODO |
| TX / RX Frequency Range | TODO |
| TX Power Levels | TODO |
| Bandwidth Support | TODO |
| Receiver Architecture | TODO |
| Repeater Capable | TODO |
| Split CTCSS / DCS | TODO |
| Antenna Connector | TODO |
| Programming Method | TODO |

## {title} — Complete Menu & Settings Reference

| Menu # | Label | Options | Default | Explanation & Recommended Setting |
| --- | --- | --- | --- | --- |
| TODO | | | | |

## {title} — Step-by-Step Common Configurations

### Simplex with CTCSS / DCS
*TODO*

### GMRS Repeater (+5 MHz Offset)
*TODO*

### Power, Bandwidth, & Squelch
*TODO*

### PC / App Programming
*TODO*

## {title} — Troubleshooting, Quirks & Recommended Upgrades

*TODO*
"""
    else:
        body = f"""# {title}

> **STUB FILE — READY FOR RESEARCH / SCRAPER MODEL**
> Follow `docs/SCRAPER_BRIEF.md` and `data/templates/rf_concept_template.md`, then update `status: verified` in the frontmatter above and delete this notice.

## Research Checklist (Must Cover)

{checklist}

## Suggested Authoritative Sources

{sources_list}

## {title} — Executive Summary

*TODO*

## {title} — Technical Principles & Physics

*TODO*

## {title} — Reference Tables & Quick Math

*TODO*

## {title} — Practical Radio Settings & Hardware Decisions

*TODO*

## {title} — Common Myths & Troubleshooting

*TODO*
"""

    return f"---\n{fm_yaml}\n---\n\n{body}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Scaffold curated Markdown stubs from sources/catalog.yaml.")
    parser.add_argument("--status", action="store_true", help="Only display collection progress without creating files.")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing files (use with caution).")
    args = parser.parse_args()

    entries = load_catalog(CATALOG_PATH)
    created = 0
    skipped = 0
    counts: dict[str, int] = {"verified": 0, "draft": 0, "pending": 0, "missing": 0, "other": 0}

    print(f"Catalog: {CATALOG_PATH.relative_to(REPO_ROOT)} ({len(entries)} entries)\n")
    print(f"{'PRIORITY':<8} {'STATUS':<12} {'ID':<32} {'TARGET PATH'}")
    print("-" * 100)

    for entry in entries:
        target = REPO_ROOT / entry["target_path"]
        file_status = extract_frontmatter_status(target)

        if not args.status and (not target.exists() or args.overwrite):
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(render_stub(entry), encoding="utf-8")
            created += 1
            file_status = "pending"
        elif not args.status:
            skipped += 1

        display_status = file_status if file_status is not None else "missing"
        if display_status in counts:
            counts[display_status] += 1
        else:
            counts["other"] += 1

        print(f"{entry.get('priority', 'P2'):<8} {display_status:<12} {entry['id']:<32} {entry['target_path']}")

    print("-" * 100)
    print(
        f"Summary: verified={counts['verified']} | draft={counts['draft']} | "
        f"pending={counts['pending']} | missing={counts['missing']}"
    )
    if not args.status:
        print(f"Files created: {created} | Existing files preserved: {skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
