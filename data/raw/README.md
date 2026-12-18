# Raw Source Downloads (`data/raw/`)

Place downloaded raw artifacts here before converting or summarizing them into `data/curated/`:

- `data/raw/manuals/` — Official PDF user manuals for each radio (e.g., `baofeng_uv5r_manual.pdf`, `wouxun_kg935g_plus_manual.pdf`, `midland_mxt575_manual.pdf`).
- `data/raw/repeaters/` — Exported local/travel repeater CSV files from MyGMRS, RepeaterBook, or CHIRP (see `sample_repeaters.csv` for column format).
- `data/raw/fcc/` — Official 47 CFR Part 95 extracts or FCC OET documents.
- `data/raw/articles/` — Saved HTML/PDF technical guides or manufacturer spec sheets.

Large binaries (`.pdf`, `.html`, `.zip`) in this folder are ignored by `.gitignore` so the repository stays lightweight.

### Converting a PDF Manual to Markdown
```bash
python3 scripts/extract_pdf.py data/raw/manuals/baofeng_uv5r_manual.pdf \
  --out data/curated/radios/baofeng_uv5r/baofeng_uv5r_manual_extracted.md \
  --radio "Baofeng UV-5R" \
  --category "radios/baofeng_uv5r"
```

### Importing an Offline Local Repeater CSV for Field Lookup
```bash
python3 scripts/import_repeaters_csv.py data/raw/repeaters/my_state_repeaters.csv \
  --region "My Home State" \
  --out data/curated/repeaters/local_repeaters_my_state.md \
  --source-url "https://mygmrs.com"
```
