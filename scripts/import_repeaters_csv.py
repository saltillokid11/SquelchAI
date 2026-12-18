#!/usr/bin/env python3
"""
Convert an exported GMRS repeater CSV (from CHIRP, MyGMRS, RepeaterBook, or a custom sheet)
into a clean, RAG-ready Markdown directory in data/curated/repeaters/ for 100% offline lookup.

Supported CSV column layouts (auto-detected, case-insensitive):
  - Custom / MyGMRS-style:
      name, city, county, state, rx_freq, tx_freq, offset, tx_tone, rx_tone, access, notes
  - CHIRP CSV export:
      Name, Frequency, Duplex, Offset, Tone, rToneFreq, cToneFreq, DtcsCode, Comment

Usage:
    python3 scripts/import_repeaters_csv.py data/raw/repeaters/my_area.csv \
        --region "Pacific Northwest" \
        --out data/curated/repeaters/local_repeaters_pnw.md \
        --source-url "https://mygmrs.com"
"""

from __future__ import annotations

import argparse
import csv
import datetime
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    print("Error: PyYAML is required. Install dependencies with: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)

GMRS_REPEATER_LABELS = {
    "462.5500": "15R (Ch 23)",
    "462.5750": "16R (Ch 24)",
    "462.6000": "17R (Ch 25)",
    "462.6250": "18R (Ch 26)",
    "462.6500": "19R (Ch 27)",
    "462.6750": "20R (Ch 28)",
    "462.7000": "21R (Ch 29)",
    "462.7250": "22R (Ch 30)",
}


def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def pick(row: dict[str, str], *candidates: str, default: str = "") -> str:
    lower_map = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k is not None}
    for cand in candidates:
        val = lower_map.get(cand.lower(), "")
        if val:
            return val
    return default


def format_freq(val: str) -> str:
    if not val:
        return ""
    try:
        return f"{float(val):.4f}"
    except ValueError:
        return val.strip()


def normalize_row(row: dict[str, str]) -> dict[str, str] | None:
    rx_raw = pick(row, "rx_freq", "output", "output freq", "frequency", "freq", "rx")
    rx_freq = format_freq(rx_raw)
    if not rx_freq:
        return None

    name = pick(row, "name", "callsign", "repeater", "label", default="Unnamed Repeater")
    city = pick(row, "city", "location", "nearest city", "town", default="")
    county = pick(row, "county", default="")
    state = pick(row, "state", "region", "st", default="General")

    duplex = pick(row, "duplex", default="")
    offset = pick(row, "offset", default="")
    tx_raw = pick(row, "tx_freq", "input", "input freq", "tx", default="")

    tx_freq = format_freq(tx_raw)
    if not tx_freq:
        try:
            rx_val = float(rx_freq)
            if duplex == "+" and offset:
                tx_freq = f"{rx_val + float(offset):.4f}"
            elif duplex == "-" and offset:
                tx_freq = f"{rx_val - float(offset):.4f}"
            elif rx_freq in GMRS_REPEATER_LABELS:
                tx_freq = f"{rx_val + 5.0:.4f}"
                offset = "+5.0 MHz"
            else:
                tx_freq = rx_freq
        except ValueError:
            tx_freq = rx_raw

    if not offset:
        if duplex in {"+", "-"}:
            offset = f"{duplex}5.0 MHz" if rx_freq in GMRS_REPEATER_LABELS else duplex
        elif rx_freq in GMRS_REPEATER_LABELS and tx_freq != rx_freq:
            offset = "+5.0 MHz"
        else:
            offset = "Simplex"

    # Tone extraction (handles both custom columns and CHIRP export format)
    tone_mode = pick(row, "tone", default="")
    tx_tone = pick(row, "tx_tone", "uplink tone", "input tone", "pl", "ctcss", "rtonefreq", default="")
    rx_tone = pick(row, "rx_tone", "downlink tone", "output tone", "ctonefreq", default="")
    dtcs = pick(row, "dtcs", "dcs", "dtcscode", default="")

    if tone_mode.upper() == "DTCS" and dtcs:
        tx_tone = f"DCS {dtcs}"
        rx_tone = f"DCS {dtcs}"
    elif tone_mode.upper() == "TONE" and tx_tone:
        rx_tone = "None (CSQ)"
    elif tone_mode.upper() == "TSQL" and rx_tone:
        tx_tone = rx_tone
    elif tone_mode.upper() == "CROSS":
        cross_mode = pick(row, "crossmode", default="")
        if cross_mode:
            tx_tone = f"{tx_tone} ({cross_mode})"

    if not tx_tone:
        tx_tone = "None"
    if not rx_tone:
        rx_tone = "None (CSQ)"

    access = pick(row, "access", "use", "status", "open/closed", default="Check local policy")
    notes = pick(row, "notes", "comment", "comments", "description", default="")
    channel_label = GMRS_REPEATER_LABELS.get(rx_freq, "Custom")

    loc_parts = [p for p in [city, county] if p]
    location_str = ", ".join(loc_parts) if loc_parts else state

    return {
        "state": state,
        "name": name.replace("|", "/"),
        "location": location_str.replace("|", "/"),
        "channel": channel_label,
        "rx_freq": rx_freq,
        "tx_freq": tx_freq,
        "offset": offset,
        "tx_tone": tx_tone.replace("|", "/"),
        "rx_tone": rx_tone.replace("|", "/"),
        "access": access.replace("|", "/"),
        "notes": notes.replace("|", "/"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert a GMRS repeater CSV into a RAG-ready offline Markdown directory.")
    parser.add_argument("csv_path", type=Path, help="Input CSV file (CHIRP, MyGMRS, RepeaterBook, or custom).")
    parser.add_argument("--region", type=str, required=True, help="Human-readable region name (e.g., 'Oregon & Washington').")
    parser.add_argument("--out", type=Path, required=True, help="Output Markdown path under data/curated/repeaters/.")
    parser.add_argument("--source-title", type=str, default="Exported Offline GMRS Repeater Directory", help="Source citation title.")
    parser.add_argument("--source-url", type=str, default="https://mygmrs.com", help="Origin directory URL.")
    args = parser.parse_args()

    if not args.csv_path.exists():
        print(f"Error: CSV file not found: {args.csv_path}", file=sys.stderr)
        return 1

    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    total = 0

    with args.csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for raw_row in reader:
            norm = normalize_row(raw_row)
            if norm is None:
                continue
            grouped[norm["state"]].append(norm)
            total += 1

    if total == 0:
        print("Error: No valid repeater rows with a recognizable frequency column found in CSV.", file=sys.stderr)
        return 1

    today = datetime.date.today().isoformat()
    doc_id = f"offline-repeaters-{slugify(args.region)}"

    fm = {
        "id": doc_id,
        "title": f"Offline GMRS Repeater Directory — {args.region}",
        "category": "repeaters",
        "doc_type": "repeater_guide",
        "radio_model": "General",
        "fcc_part": "Part 95E (GMRS)",
        "status": "verified",
        "last_updated": today,
        "tags": ["gmrs", "repeaters", "offline-directory", slugify(args.region)],
        "sources": [
            {
                "title": f"{args.source_title} ({args.csv_path.name})",
                "url": args.source_url,
            }
        ],
    }

    lines: list[str] = [
        f"# Offline GMRS Repeater Directory — {args.region}",
        "",
        f"## Offline GMRS Repeaters ({args.region}) — Usage & Field Notes",
        "",
        f"- **Snapshot Date**: `{today}` (`{total}` repeaters imported from `{args.csv_path.name}`).",
        "- **How to Program in the Field**: Set your radio's **RX frequency** to `RX (MHz)`, **TX frequency** to `TX (MHz)` (standard `+5.000 MHz` offset), and **TX CTCSS/DCS tone** to `TX Tone`. Leave **RX Tone** off (`CSQ`) during weak-signal or emergency listening so you can still hear the repeater if tones change.",
        "- **Etiquette**: Verify whether the repeater is listed as `Open` or `Permission Required`. Always announce your FCC GMRS callsign and wait for the courtesy beep between transmissions.",
        "",
    ]

    for state in sorted(grouped.keys()):
        rows = sorted(grouped[state], key=lambda r: (r["location"].lower(), r["rx_freq"]))
        lines.append(f"## {args.region} GMRS Repeaters — {state}")
        lines.append("")
        lines.append("| Repeater / Callsign | Location | GMRS Slot | RX (MHz) | TX (MHz) | Offset | TX Tone | RX Tone | Access | Notes |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for r in rows:
            lines.append(
                f"| {r['name']} | {r['location']} | {r['channel']} | {r['rx_freq']} | {r['tx_freq']} | "
                f"{r['offset']} | {r['tx_tone']} | {r['rx_tone']} | {r['access']} | {r['notes']} |"
            )
        lines.append("")

    fm_yaml = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True).strip()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(f"---\n{fm_yaml}\n---\n\n" + "\n".join(lines), encoding="utf-8")

    print(f"Imported {total} repeater(s) across {len(grouped)} state/group(s) -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
