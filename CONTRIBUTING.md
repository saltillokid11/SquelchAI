# Contributing to SquelchAI

Contributions are welcome! Whether you want to add a new GMRS handheld or mobile radio, fill in one of the pending guides in `sources/catalog.yaml`, or improve the RAG chunking and retrieval scripts, here is how to get started.

## Adding or Completing Documentation

1. Check [`sources/catalog.yaml`](sources/catalog.yaml) (or run `python3 scripts/scaffold_stubs.py --status`) to see which radio profiles or RF guides are still `pending`.
2. Follow [`docs/SCRAPER_BRIEF.md`](docs/SCRAPER_BRIEF.md) and the templates in [`data/templates/`](data/templates/):
   - Use authoritative sources only (official PDF manuals, 47 CFR Part 95 eCFR, CHIRP Wiki, Miklor, ARRL, MyGMRS).
   - Never guess menu numbers, FCC IDs, frequency splits, or wattage specs. Mark anything unconfirmed as `UNVERIFIED`.
   - Always separate FCC Part 95E legal compliance from hardware capability.
   - Include real source citations in the YAML frontmatter `sources:` list and set `status: verified`.
3. Validate your changes before opening a PR:
   ```bash
   python3 scripts/validate_docs.py
   ```
4. Do **not** commit copyrighted PDF manuals (`data/raw/`), generated chunks (`data/processed/`), or ChromaDB binaries (`data/chroma_db/`). Commit clean, original, well-cited Markdown in `data/curated/`.

## Adding a New Radio Model

1. Add an entry under `radios:` in [`sources/catalog.yaml`](sources/catalog.yaml).
2. Run `python3 scripts/scaffold_stubs.py` to generate the stub file.
3. Fill in the profile using verified manual specs, set `status: verified`, and run `python3 scripts/validate_docs.py`.
