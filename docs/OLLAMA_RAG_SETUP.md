# Setting Up Your Local Ollama + Llama RAG Pipeline

This guide walks through every step to turn `data/curated/` into a local **GMRS & RF Expert** powered by **Ollama** and **Llama**.

---

## Architecture Overview

```
data/raw/ (PDF manuals)
   │  scripts/extract_pdf.py  (optional)
   ▼
data/curated/**/*.md  (clean Markdown + YAML frontmatter — source of truth)
   │  scripts/validate_docs.py
   ▼
scripts/chunk_and_index.py
   ├──► data/processed/chunks.jsonl  (portable chunk export)
   └──► Ollama (/api/embed: nomic-embed-text) ──► ChromaDB (data/chroma_db/)
                                                       │
                                                       ▼
User Question ──► scripts/query_rag.py ──► Top-K Chunks ──► Ollama (llama3.1 / gmrs-expert)
```

---

## Step 1: Set Up Python Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

---

## Step 2: Pull Ollama Models (Embeddings + Llama)

Make sure Ollama is running (`ollama serve` or system service), then pull an embedding model and a Llama chat model:

```bash
# 1. Local embedding model (fast, great for technical docs)
ollama pull nomic-embed-text
# Optional higher-accuracy alternative:
# ollama pull mxbai-embed-large

# 2. Local Llama generation model (pick based on your RAM/VRAM)
ollama pull llama3.1:8b          # ~5 GB — solid daily driver (8-16 GB RAM/VRAM)
# Alternatives:
# ollama pull llama3.2:3b        # ~2 GB — lightweight/CPU-friendly
# ollama pull llama3.3:70b       # ~43 GB — workstation/multi-GPU
```

### Optional (Recommended): Build the Custom `squelchai` Ollama Model

We include a tuned `ollama/Modelfile` with low temperature (`0.2`), 8192 context window, and strict FCC/RF grounding rules:

```bash
ollama create squelchai -f ollama/Modelfile
```

Then update `.env`:
```env
OLLAMA_CHAT_MODEL=squelchai
```

---

## Step 3: Populate & Validate the Knowledge Base

1. **Generate Markdown stubs** for all radios & RF topics in `sources/catalog.yaml`:
   ```bash
   python3 scripts/scaffold_stubs.py
   ```
2. **Use your web-scraping / research model** with `docs/SCRAPER_BRIEF.md` to fill each file in `data/curated/` and mark its frontmatter `status: verified`.
   - If you download PDF user manuals into `data/raw/manuals/`, extract them first:
     ```bash
     python3 scripts/extract_pdf.py data/raw/manuals/baofeng_uv5r.pdf \
       --out data/curated/radios/baofeng_uv5r/baofeng_uv5r_manual_extracted.md \
       --radio "Baofeng UV-5R" \
       --category "radios/baofeng_uv5r"
     ```
   - Before heading off-grid, export your home state / travel-corridor repeaters as CSV (from MyGMRS, RepeaterBook, or CHIRP) into `data/raw/repeaters/` and import them into the RAG:
     ```bash
     python3 scripts/import_repeaters_csv.py data/raw/repeaters/my_area.csv \
       --region "My Home State" \
       --out data/curated/repeaters/local_repeaters_my_area.md
     ```
3. **Check collection progress**:
   ```bash
   python3 scripts/scaffold_stubs.py --status
   ```
4. **Validate all curated Markdown files**:
   ```bash
   python3 scripts/validate_docs.py
   ```

---

## Step 4: Chunk & Index into ChromaDB (Using Ollama Embeddings)

First, you can preview/export chunks without calling Ollama:
```bash
python3 scripts/chunk_and_index.py --export-only
```

When Ollama is running with `nomic-embed-text` pulled, build the vector database:
```bash
python3 scripts/chunk_and_index.py --rebuild
```

> **Tip**: By default, only `status: verified` documents are indexed so incomplete stubs never pollute RAG answers. Pass `--include-drafts` if you want to test draft files too.

---

## Step 5: Query Your Local Radio Expert

### One-Shot CLI Queries
```bash
python3 scripts/query_rag.py "What is the max power on GMRS channel 12 vs channel 20?"
python3 scripts/query_rag.py --radio "Baofeng UV-5R" "Explain menu items 25, 26, and 13 for repeater setup."
python3 scripts/query_rag.py --category repeaters "How do I program a +5 MHz offset with split tones?"
```

### Interactive Chat Session
```bash
python3 scripts/query_rag.py --interactive
```

---

## Alternative Option: Using Open WebUI or AnythingLLM (No Custom Python Needed)

Because `data/curated/` consists of clean, heading-structured Markdown files with YAML frontmatter, you can also load the entire folder directly into a local GUI:

1. **Open WebUI (with Ollama backend)**:
   - Open **Workspace → Knowledge → Create Knowledge Base** (e.g., `GMRS & RF Expert`).
   - Upload all `status: verified` `.md` files from `data/curated/` (and PDF manuals from `data/raw/manuals/`).
   - Set **Settings → Documents → Embedding Model Engine** to **Ollama** (`nomic-embed-text`), Chunk Size `1200`, Overlap `200`.
   - Create a custom Model in Open WebUI using `squelchai` (or `llama3.1:8b`), attach the `GMRS & RF Expert` Knowledge Base, and chat!
2. **AnythingLLM**:
   - Connect to your local Ollama instance (`http://localhost:11434`), pick `llama3.1:8b` and `nomic-embed-text`, and drag-and-drop `data/curated/` into a workspace.

---

## Tuning Tips for Better Technical Radio Answers

- **Keep chunk sizes around 1000–1400 chars**: Large menu tables (like Baofeng UV-5R menus 0–40) work best when split cleanly by heading/row rather than mid-sentence.
- **Keep `temperature` low (`0.1`–`0.25`)**: Radio frequencies, CTCSS Hz values, and menu numbers must be exact—low temperature prevents creative hallucinations.
- **Filter by `--radio` when asking menu questions**: Prevents Baofeng UV-5R menu numbers from being confused with Baofeng UV-5G Plus or Wouxun KG-935G Plus menus!
- **Re-run `--rebuild` whenever you verify new docs**: Indexing 20–30 Markdown files locally with `nomic-embed-text` typically takes only a few seconds.
