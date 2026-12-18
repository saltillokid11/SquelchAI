# Researcher / Scraper Model Brief & Ingestion Instructions

Use this guide to instruct your web-enabled / scraping AI model to populate `data/curated/` cleanly, accurately, and in a format optimized for local **Ollama + ChromaDB RAG**.

---

## 1. How the Workflow Works

1. **Generate empty stubs** from `sources/catalog.yaml`:
   ```bash
   python3 scripts/scaffold_stubs.py
   ```
2. **Assign one topic or radio at a time** (from `sources/catalog.yaml`) to your web-scraping / deep-research model using the prompt templates in Section 4 below.
3. **Save official PDF manuals** (when found) into `data/raw/manuals/` and optionally extract them with `scripts/extract_pdf.py`.
4. **Update the file in `data/curated/...`** and change its frontmatter `status: pending` -> `status: verified` (also update `sources/catalog.yaml` if tracking progress there).
5. **Validate every file** before indexing:
   ```bash
   python3 scripts/validate_docs.py
   ```
6. **Re-index into Ollama RAG**:
   ```bash
   python3 scripts/chunk_and_index.py --rebuild
   ```

---

## 2. Hard Rules for the Scraping / Research Model

Give these rules verbatim to any model populating `data/curated/`:

1. **Authoritative sources first**:
   - Radio specs & menu numbers: Official manufacturer PDF manuals (`baofengradio.com`, `baofengtech.com`, `midlandusa.com`, `buytwowayradios.com`, `bettersaferadio.com`, `radioddity.com`, `tidradio.com`, `rockytalkie.com`, `ruggedradios.com`), Miklor (`miklor.com`), and CHIRP Wiki (`chirp.danplanet.com`).
   - Legal & channel rules: US eCFR Title 47 Part 95 (`ecfr.gov`) and FCC (`fcc.gov`).
   - Repeater practices: `mygmrs.com`, `repeaterbook.com`.
   - RF & antenna physics: ARRL references, Times Microwave coax spec sheets, FCC OET Bulletin 65.
2. **Zero guessing on numbers**:
   - NEVER guess a radio's menu number, button sequence, frequency range, FCC ID, wattage tier, or connector polarity (SMA-Male vs SMA-Female).
   - If a detail cannot be confirmed from an official manual or verified technical reference, write `UNVERIFIED — check official manual` rather than fabricating it.
3. **Preserve exact YAML frontmatter**:
   - Every Markdown file in `data/curated/` MUST start with valid YAML frontmatter matching the templates in `data/templates/`.
4. **Write for RAG chunking**:
   - Use clear `##` and `###` Markdown headings (the chunker splits by heading boundaries and attaches the heading to chunk metadata!).
   - Keep each section self-contained: repeat the radio model name inside key sections (e.g., `## Baofeng UV-5R — Complete Menu Reference (0–40)` instead of just `## Menu`), so isolated chunks never lose context.
   - Use clean Markdown tables for menu items, channel charts, privacy code mappings, coax loss numbers, and comparison matrices.
5. **Separate FCC legality from hardware capability**:
   - Whenever covering non-Part-95E hardware (such as the Baofeng UV-5R) or "unlocked" firmware modes, explicitly note legal compliance under 47 CFR Part 95 Subpart E vs Part 97.
6. **Cite every source**:
   - Populate `sources:` in the YAML frontmatter with exact URLs and document titles (plus manual revision/year if known).

---

## 3. Required YAML Frontmatter Schema

Every curated Markdown file must contain:

```yaml
---
id: baofeng-uv5r
title: "Baofeng UV-5R — Complete Reference & Settings Guide"
category: radios/baofeng_uv5r
doc_type: radio_profile          # radio_profile | rf_concept | standard | repeater_guide | operations
radio_model: "Baofeng UV-5R"     # Omit or set to "General" for non-radio RF docs
manufacturer: "Baofeng"          # Optional for non-radio docs
fcc_part: "Part 97 (Amateur)"    # Part 95E | Part 95B | Part 97 | General
status: verified                 # pending | draft | verified
last_updated: "2026-12-17"
tags:
  - baofeng
  - uv-5r
  - menu-settings
  - chirp
sources:
  - title: "Baofeng UV-5R Official User Manual"
    url: "https://example.com/actual-verified-url"
---
```

---

## 4. Copy-Paste Prompt Templates for Your Scraping Model

### Prompt A — Researching a Specific Radio (UV-5R, Handheld, or Truck Mobile)

> **Task**: Research the **[RADIO MODEL NAME]** using official manufacturer manuals, FCC authorization info, and authoritative technical guides (e.g., BuyTwoWayRadios, Miklor, CHIRP Wiki, BetterSafeRadio).
>
> Produce a complete, RAG-ready Markdown document following `data/templates/radio_profile_template.md` and covering every item listed in `sources/catalog.yaml` under `id: [CATALOG_ID]`.
>
> **Requirements**:
> 1. Start with exact YAML frontmatter (`status: verified`, accurate `sources:` list with real URLs you actually accessed).
> 2. Include a **verified specifications table** (FCC ID, FCC Part acceptance, TX/RX frequencies, exact wattage tiers, receiver type—superheterodyne vs direct-conversion SoC, antenna connector gender on the radio body, IP rating, battery/12V draw, programming cable/software).
> 3. Include the **complete menu & settings table** (menu number, label, options, default, plain-English explanation of what it does and when to change it).
> 4. Include **step-by-step guides** for:
>    - Setting up a simplex channel with CTCSS/DCS
>    - Programming a GMRS repeater (+5 MHz offset + split/matched tones)
>    - Switching High/Low power, Wide/Narrow bandwidth, and adjusting squelch
>    - Programming via CHIRP / OEM CPS / Bluetooth app
> 5. Include **common quirks, limitations, troubleshooting, and recommended accessories** (antennas, cables, wiring for truck mobiles).
> 6. Repeat the radio's name in major `##` section headings so RAG chunks remain self-contained.
> 7. Never fabricate menu numbers or specs—flag anything not confirmed in the official manual as `UNVERIFIED`.

### Prompt B — Researching an RF / Repeater / Standards Topic

> **Task**: Research **[TOPIC TITLE]** (from `sources/catalog.yaml`, `id: [CATALOG_ID]`) using authoritative technical and regulatory sources (eCFR Title 47 Part 95, ARRL references, Times Microwave coax specs, MyGMRS.com, FCC OET Bulletin 65).
>
> Produce a complete, RAG-ready Markdown document following `data/templates/rf_concept_template.md`.
>
> **Requirements**:
> 1. Start with valid YAML frontmatter (`status: verified`, exact `sources:` URLs you accessed).
> 2. Explain **both the physics/rules ("why") and the practical radio setting or hardware choice ("what to do in the field")**.
> 3. Include concrete Markdown reference tables, formulas with worked examples (e.g., radio horizon, dBm/wattage, SWR loss, coax dB loss at 462 MHz), and myth-busting callouts.
> 4. Repeat the topic name in major `##` headings so isolated RAG chunks preserve full context.
> 5. Include a **Troubleshooting / Decision Matrix** section answering real operator questions.

### Prompt C — Converting a Raw Extracted PDF Manual into a Clean Profile

> **Task**: Below is text extracted from the official PDF manual for **[RADIO MODEL NAME]** (via `scripts/extract_pdf.py`). Convert it into a clean, well-structured Markdown profile matching `data/templates/radio_profile_template.md`. Fix OCR/line-wrap artifacts, turn menu descriptions into a clean Markdown table, keep every technical spec and warning accurate to the source PDF, and add `sources:` referencing the manual title/revision.
