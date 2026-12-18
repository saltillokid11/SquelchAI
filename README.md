<p align="center">
  <img src="assets/squelchai-icon.png" alt="SquelchAI Icon" width="140" />
</p>

<h1 align="center">SquelchAI</h1>

<p align="center">
  <strong>Your 100% offline GMRS, FRS &amp; RF radio expert — powered by local Ollama + Llama RAG.</strong>
</p>

<p align="center">
  <a href="#quick-start">Quick Start</a> •
  <a href="#how-it-works">How It Works</a> •
  <a href="#whats-inside-the-knowledge-base">Knowledge Base</a> •
  <a href="#offline-local-repeater-directory">Offline Repeaters</a> •
  <a href="docs/OLLAMA_RAG_SETUP.md">Ollama Setup</a> •
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

---

## What Is SquelchAI?

**SquelchAI** is an open-source, structured radio knowledge base and local **Retrieval-Augmented Generation (RAG)** pipeline built for **Ollama** (Llama 3.1 / 3.2 / 3.3).

When you are out on a trail, at camp, installing a 50W truck radio, or troubleshooting a repeater with **zero Wi-Fi and zero cell signal**, SquelchAI runs completely locally on your laptop or field machine so you can:

- Look up exact radio menus, offsets, CTCSS/DCS tones, and front-panel keypad steps without guessing.
- Choose the right channel, wattage, bandwidth (Wide vs. Narrow), and antenna for distance vs. wall penetration.
- Find nearby GMRS repeaters from your pre-loaded offline CSV snapshot — or discover repeaters blind using tone scan.
- Debug vehicle RFI (LED lightbars, alternator whine), voltage drop, SWR, and dead zones.
- Stay compliant with US **FCC 47 CFR Part 95** rules (GMRS vs. FRS vs. Part 97 amateur gear like the Baofeng UV-5R).

### Example Questions You Can Ask Offline

- *"What is the legal max power and bandwidth on GMRS Channel 12 vs. Channel 20?"*
- *"How do I program a +5 MHz repeater with split CTCSS tones from the front panel of a Wouxun KG-935G Plus?"*
- *"My 50W Midland MXT575 reboots every time I key up — what wire gauge and fuse setup do I need?"*
- *"I can hear my buddy clearly, why can't he hear me? Walk me through debugging it."*
- *"Which setting helps my signal reach farther over open terrain vs. penetrate walls indoors?"*
- *"What open GMRS repeaters are near my travel corridor, and what tone/offset do I enter?"*

---

## How It Works

SquelchAI keeps **human-readable, citation-backed Markdown documents** (`data/curated/`) cleanly separated from the **vector indexing & retrieval pipeline** (`scripts/`).

```mermaid
flowchart LR
    A["PDF Manuals & Repeater CSVs<br/>(data/raw/)"] -->|extract_pdf.py / import_repeaters_csv.py| B["Curated Markdown + YAML<br/>(data/curated/)"]
    B -->|validate_docs.py| C["Heading & Table-Aware Chunker<br/>(chunk_and_index.py)"]
    C -->|nomic-embed-text| D["Local ChromaDB<br/>(data/chroma_db/)"]
    Q["Your Question<br/>(Offline CLI / Open WebUI)"] --> E["query_rag.py"]
    D -->|Top-K Grounded Context| E
    E -->|Ollama Local LLM| F["SquelchAI Answer<br/>(llama3.1 / squelchai)"]
```

- **Grounded & anti-hallucination**: Every chunk carries metadata (`radio_model`, `category`, `section_heading`, `source_urls`), and Markdown tables repeat their column headers across split chunks so 40-item radio menus and channel charts stay accurate.
- **Metadata filtering**: Filter queries to a single radio (`--radio "Baofeng UV-5R"`) or domain (`--category repeaters`) so menu numbers never get mixed up between models.
- **UI flexible**: Use the built-in CLI (`scripts/query_rag.py`) **or** drop `data/curated/` directly into **Open WebUI** or **AnythingLLM** backed by Ollama.

---

## What's Inside the Knowledge Base

The master catalog ([`sources/catalog.yaml`](sources/catalog.yaml)) organizes **32 structured guides** across two pillars:

### 1. Radio Profiles (16 Models)
- **Baofeng UV-5R (Dedicated Reference)** — Complete Menu 0–40 reference, VFO vs. MR mode, CHIRP & FTDI cable guide, RDA1846 receiver quirks, and FCC Part 97 vs. Part 95E legality compared to the Baofeng UV-5G Plus.
- **Top 10 Popular GMRS Handhelds (HTs)** — Wouxun KG-935G Plus, Wouxun KG-UV9G Pro, BTECH GMRS-PRO (+ GMRS-V2), Baofeng UV-5G Plus, Radioddity GM-30/Plus, Tidradio TD-H3 & TD-H8 GMRS, Rocky Talkie 5W, Midland GXT1000VP4 & GXT67 Pro, Rugged Radios GMR2 Plus, Wouxun KG-S88G.
- **Top 5 Common Truck / Mobile GMRS Radios** — Midland MXT275 (15W), Midland MXT575 (50W), Wouxun KG-1000G Plus (50W), BTECH GMRS-50V2 (50W), Rugged Radios GMR45 (45W) *(plus notes on Midland MXT500 & Radioddity DB40-G)*.

### 2. RF Engineering, FCC Rules & Field Mastery (16 Core Guides)
- **RF Propagation & Range vs. Wall Penetration** — UHF vs. VHF wavelengths, Wideband (25 kHz) vs. Narrowband (12.5 kHz), wattage/dBm math, antenna radiation patterns, squelch/Monitor, superheterodyne vs. SoC.
- **Frequency & Channel Selection + FCC Part 95 Rules** — Official 22-channel & 8-repeater chart (included & verified), scenario-to-channel decision matrix, CB/MURS/GMRS/Ham comparison, immediate-family rules, prohibited uses, FAA height limits, and Canada/Mexico travel rules.
- **Repeaters & Zero-Internet Field Discovery** — +5 MHz offsets, duplexers, split CTCSS/DCS tones, Travel Tone (`141.3 Hz`), blind repeater scanning & tone scan, front-panel-only programming, and dead-zone recovery.
- **Antennas, Coax, SWR, Truck Installs & Home Base Stations** — NMO roof vs. ditch mounts, ground planes, RG-58 vs. LMR-400 loss at 462 MHz, NEC Article 810 lightning grounding, NOAA weather & PACE emergency comms.
- **DC Electrical & Radio Hardware** — Ohm's/Power Law, 12V AWG voltage drop, Li-Ion/LiFePO4 duty-cycle math, linear vs. switching PSUs, NanoVNA/TinySA diagnostics, mic/headset pinouts.
- **Firmware, Programming & On-Air Etiquette** — OEM updates, Part 95E locked vs. unlocked compliance, CHIRP/CPS, mic technique, repeater courtesy, plain English vs. 10-codes.
- **RFI / Noise Hunting & Field Troubleshooting** — Fixing LED lightbar & alternator noise, Mix 31/43 ferrites, and step-by-step field diagnostic playbooks.

> **Current Status**: This repository ships with the full framework, validation/indexing/query scripts, a verified FCC Part 95 channel chart ([`gmrs_frs_channel_chart.md`](data/curated/gmrs_frs_standards/gmrs_frs_channel_chart.md)), and pre-scaffolded stubs for all remaining guides. Run `python3 scripts/scaffold_stubs.py --status` to see verified vs. pending docs.

---

## Quick Start

### Prerequisites
- **Python 3.10+**
- **[Ollama](https://ollama.com/)** installed locally

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/<your-username>/squelchai.git
cd squelchai

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### 2. Pull Local Ollama Models
```bash
# Embedding model for semantic search
ollama pull nomic-embed-text

# Local Llama model (pick based on your RAM/VRAM)
ollama pull llama3.1:8b

# Create the grounded SquelchAI model profile
ollama create squelchai -f ollama/Modelfile
```

### 3. Validate & Index the Knowledge Base
```bash
# Verify frontmatter, citations, and formatting
python3 scripts/validate_docs.py

# Chunk verified docs & build the local ChromaDB vector index
python3 scripts/chunk_and_index.py --rebuild
```

### 4. Ask SquelchAI Anything (100% Offline)
```bash
# Interactive chat session
python3 scripts/query_rag.py --interactive

# One-shot query
python3 scripts/query_rag.py "What is the max power on GMRS channel 12 vs channel 20?"

# Filter to a specific radio or category
python3 scripts/query_rag.py --radio "Baofeng UV-5R" "How do I set a +5 MHz repeater offset?"
python3 scripts/query_rag.py --category repeaters "Explain the 141.3 Hz travel tone"

# Or talk hands-free with local Whisper Speech-to-Text (see docs/VOICE_COPILOT.md)
pip install -r requirements-voice.txt
python3 scripts/voice_copilot.py --speak
```

---

## Offline Local Repeater Directory

Before heading off-grid, export repeaters for your home state or trip corridor as a CSV (from MyGMRS, RepeaterBook, or CHIRP — see [`data/raw/repeaters/sample_repeaters.csv`](data/raw/repeaters/sample_repeaters.csv)) and import them into SquelchAI:

```bash
python3 scripts/import_repeaters_csv.py data/raw/repeaters/my_area.csv \
  --region "Pacific Northwest" \
  --out data/curated/repeaters/local_repeaters_pnw.md

python3 scripts/chunk_and_index.py --rebuild
```

You can also convert any downloaded PDF radio manual into frontmatter-tagged Markdown:

```bash
python3 scripts/extract_pdf.py data/raw/manuals/baofeng_uv5r.pdf \
  --out data/curated/radios/baofeng_uv5r/baofeng_uv5r_manual_extracted.md \
  --radio "Baofeng UV-5R" \
  --category "radios/baofeng_uv5r"
```

---

## Populating Pending Guides

Want to populate the remaining stubs with a web-enabled research model or manual curation?
See [`docs/SCRAPER_BRIEF.md`](docs/SCRAPER_BRIEF.md) for copy-paste prompt templates, citation rules, and formatting standards, and [`docs/OLLAMA_RAG_SETUP.md`](docs/OLLAMA_RAG_SETUP.md) for advanced tuning and Open WebUI / AnythingLLM setup.

---

## Repository Layout

```text
squelchai/
├── assets/
│   └── squelchai-icon.png           # Project icon
├── sources/
│   └── catalog.yaml                 # Master checklist (16 radios + 16 RF/standards/ops guides)
├── docs/
│   ├── SCRAPER_BRIEF.md             # Prompt templates & rules for populating guides
│   ├── KNOWLEDGE_CURRICULUM.md      # Full RF & GMRS expert syllabus
│   └── OLLAMA_RAG_SETUP.md          # Detailed Ollama, ChromaDB, & Open WebUI guide
├── ollama/
│   └── Modelfile                    # Grounded Ollama system prompt (`squelchai`)
├── data/
│   ├── raw/                         # Local PDF manuals & repeater CSVs (gitignored binaries)
│   ├── templates/                   # Markdown + YAML frontmatter templates
│   ├── curated/                     # Verified Markdown knowledge base (source of truth)
│   ├── processed/                   # Generated chunks.jsonl (gitignored)
│   └── chroma_db/                   # Local ChromaDB vector store (gitignored)
└── scripts/
    ├── scaffold_stubs.py            # Generate stubs from catalog.yaml & check progress
    ├── validate_docs.py             # Validate YAML frontmatter, citations, & headings
    ├── extract_pdf.py               # Convert PDF manuals to Markdown
    ├── import_repeaters_csv.py      # Import MyGMRS/RepeaterBook/CHIRP repeater CSVs
    ├── chunk_and_index.py           # Heading & table-aware chunker -> Ollama -> ChromaDB
    ├── query_rag.py                 # Offline CLI & interactive RAG assistant
    └── voice_copilot.py             # Offline Push-to-Talk Voice Copilot (Whisper STT + TTS)
```

---

## Regulatory Disclaimer

SquelchAI is an educational and technical reference tool. In the United States, transmitting on **GMRS** requires an active **FCC Part 95E license** and FCC Part 95E type-accepted equipment (standard Part 97 amateur radios such as the Baofeng UV-5R are not type-accepted for GMRS transmit). Always verify local laws (including Canadian ISED and international regulations) and official FCC Part 95 rules before transmitting.

## License

MIT — see [`LICENSE`](LICENSE). Contributions welcome via [`CONTRIBUTING.md`](CONTRIBUTING.md).
