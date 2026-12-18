#!/usr/bin/env python3
"""
Heading-aware Markdown chunker & local Ollama -> ChromaDB indexer.

1. Reads curated Markdown files from data/curated/ (by default only status: verified).
2. Splits documents along ## / ### heading boundaries and sub-chunks oversized sections
   while preserving document metadata and section headings on every chunk.
3. Exports portable JSONL to data/processed/chunks.jsonl (useful for auditing or importing
   into other RAG tools).
4. Embeds chunks using local Ollama (/api/embed) and stores them in local ChromaDB.

Usage:
    python3 scripts/chunk_and_index.py --export-only      # Test chunking without Ollama/ChromaDB
    python3 scripts/chunk_and_index.py --rebuild          # Full clean re-index into ChromaDB
    python3 scripts/chunk_and_index.py --include-drafts   # Also index status: draft files
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    print("Error: PyYAML is required. Install dependencies with: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

REPO_ROOT = Path(__file__).resolve().parent.parent
CURATED_DIR = REPO_ROOT / "data" / "curated"
PROCESSED_PATH = REPO_ROOT / "data" / "processed" / "chunks.jsonl"


@dataclass
class Chunk:
    chunk_id: str
    text: str
    doc_id: str
    title: str
    radio_model: str
    category: str
    doc_type: str
    fcc_part: str
    section_heading: str
    source_file: str
    source_urls: str


def parse_curated_doc(path: Path) -> tuple[dict[str, Any], str] | None:
    raw = path.read_text(encoding="utf-8")
    if not raw.startswith("---"):
        return None
    parts = raw.split("---", 2)
    if len(parts) < 3:
        return None
    fm = yaml.safe_load(parts[1])
    if not isinstance(fm, dict):
        return None
    return fm, parts[2].strip()


def split_by_headings(markdown_body: str, fallback_title: str) -> list[tuple[str, str]]:
    """Split Markdown into (heading_breadcrumb, section_text) tuples on ## and ### headings."""
    lines = markdown_body.splitlines()
    sections: list[tuple[str, list[str]]] = []
    current_h2 = fallback_title
    current_heading = fallback_title
    buffer: list[str] = []

    for line in lines:
        h2_match = re.match(r"^##\s+(.+)$", line)
        h3_match = re.match(r"^###\s+(.+)$", line)
        if h2_match:
            if buffer:
                sections.append((current_heading, buffer))
                buffer = []
            current_h2 = h2_match.group(1).strip()
            current_heading = current_h2
            buffer.append(line)
        elif h3_match:
            if buffer:
                sections.append((current_heading, buffer))
                buffer = []
            current_heading = f"{current_h2} > {h3_match.group(1).strip()}"
            buffer.append(line)
        else:
            buffer.append(line)

    if buffer:
        sections.append((current_heading, buffer))

    return [(heading, "\n".join(buf).strip()) for heading, buf in sections if "\n".join(buf).strip()]


def split_large_paragraph(para: str, max_chars: int) -> list[str]:
    """Split a single oversized paragraph or Markdown table by lines, repeating table headers."""
    lines = para.splitlines()
    table_header = ""
    if len(lines) >= 2 and lines[0].lstrip().startswith("|") and re.match(r"^\|\s*[-:| ]+\|$", lines[1].strip()):
        table_header = f"{lines[0]}\n{lines[1]}"
        body_lines = lines[2:]
    else:
        body_lines = lines

    pieces: list[str] = []
    sub = table_header
    for line in body_lines:
        cand_line = f"{sub}\n{line}".strip() if sub else line
        if len(cand_line) <= max_chars:
            sub = cand_line
        else:
            if sub and sub != table_header:
                pieces.append(sub)
            sub = f"{table_header}\n{line}".strip() if table_header else line
    if sub and sub != table_header:
        pieces.append(sub)
    return pieces


def sub_chunk_text(text: str, max_chars: int, overlap_chars: int) -> list[str]:
    """Split oversized sections by paragraphs/lines while preserving overlap and table headers."""
    if len(text) <= max_chars:
        return [text]

    paragraphs = re.split(r"\n\n+", text)
    chunks: list[str] = []
    current = ""

    for para in paragraphs:
        candidate = f"{current}\n\n{para}".strip() if current else para
        if len(candidate) <= max_chars:
            current = candidate
            continue

        # If the paragraph itself exceeds max_chars, split it cleanly (preserving table headers)
        if len(para) > max_chars:
            prefix = ""
            if current:
                # Keep a short heading-only buffer attached to the first sub-chunk instead of emitting an orphan heading
                non_heading = [ln for ln in current.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
                if not non_heading:
                    prefix = current
                else:
                    chunks.append(current)
                current = ""

            effective_max = max(300, max_chars - len(prefix) - 2) if prefix else max_chars
            sub_pieces = split_large_paragraph(para, effective_max)
            for idx, sp in enumerate(sub_pieces):
                if idx == 0 and prefix:
                    chunks.append(f"{prefix}\n\n{sp}")
                else:
                    chunks.append(sp)
            continue

        if current:
            chunks.append(current)
            tail = current[-overlap_chars:] if overlap_chars > 0 else ""
            current = f"{tail}\n\n{para}".strip() if tail else para
        else:
            current = para

    if current:
        chunks.append(current)
    return chunks


def build_chunks(
    allowed_statuses: set[str],
    chunk_size: int,
    chunk_overlap: int,
) -> list[Chunk]:
    chunks: list[Chunk] = []
    md_files = sorted(CURATED_DIR.rglob("*.md"))

    for md_path in md_files:
        parsed = parse_curated_doc(md_path)
        if parsed is None:
            continue
        fm, body = parsed
        status = str(fm.get("status", "pending"))
        if status not in allowed_statuses:
            continue

        doc_id = str(fm.get("id", md_path.stem))
        title = str(fm.get("title", md_path.stem))
        radio_model = str(fm.get("radio_model", "General"))
        category = str(fm.get("category", "general"))
        doc_type = str(fm.get("doc_type", "rf_concept"))
        fcc_part = str(fm.get("fcc_part", "General"))
        rel_path = str(md_path.relative_to(REPO_ROOT))
        sources = fm.get("sources") or []
        source_urls = "; ".join(
            f"{s.get('title', '')} ({s.get('url', '')})".strip()
            for s in sources
            if isinstance(s, dict)
        )

        sections = split_by_headings(body, title)
        chunk_idx = 0
        for heading, section_text in sections:
            # Skip heading-only preambles with no body content
            non_heading_lines = [ln for ln in section_text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
            if not non_heading_lines or len(" ".join(non_heading_lines).split()) < 8:
                continue
            pieces = sub_chunk_text(section_text, max_chars=chunk_size, overlap_chars=chunk_overlap)
            for piece in pieces:
                enriched_text = (
                    f"[Document: {title} | Radio: {radio_model} | Category: {category} | Section: {heading}]\n\n"
                    f"{piece}"
                )
                digest = hashlib.sha1(f"{rel_path}:{chunk_idx}:{enriched_text[:120]}".encode("utf-8")).hexdigest()[:12]
                chunks.append(
                    Chunk(
                        chunk_id=f"{doc_id}_{chunk_idx:04d}_{digest}",
                        text=enriched_text,
                        doc_id=doc_id,
                        title=title,
                        radio_model=radio_model,
                        category=category,
                        doc_type=doc_type,
                        fcc_part=fcc_part,
                        section_heading=heading,
                        source_file=rel_path,
                        source_urls=source_urls,
                    )
                )
                chunk_idx += 1

    return chunks


def get_ollama_embeddings(texts: list[str], ollama_host: str, embed_model: str, batch_size: int = 32) -> list[list[float]]:
    try:
        import requests
    except ImportError:
        print("Error: requests is required. Install with: pip install -r requirements.txt", file=sys.stderr)
        sys.exit(1)

    all_embeddings: list[list[float]] = []
    endpoint = f"{ollama_host.rstrip('/')}/api/embed"

    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        resp = requests.post(
            endpoint,
            json={"model": embed_model, "input": batch},
            timeout=120,
        )
        if resp.status_code != 200:
            raise RuntimeError(
                f"Ollama embedding request failed ({resp.status_code}): {resp.text}\n"
                f"Make sure Ollama is running and you pulled the model: ollama pull {embed_model}"
            )
        payload = resp.json()
        embeddings = payload.get("embeddings")
        if not embeddings or len(embeddings) != len(batch):
            raise RuntimeError(f"Unexpected embedding response from Ollama: {payload}")
        all_embeddings.extend(embeddings)

    return all_embeddings


def index_into_chroma(
    chunks: list[Chunk],
    chroma_dir: Path,
    collection_name: str,
    ollama_host: str,
    embed_model: str,
    rebuild: bool,
) -> None:
    try:
        import chromadb
    except ImportError:
        print("Error: chromadb is required. Install with: pip install -r requirements.txt", file=sys.stderr)
        sys.exit(1)

    chroma_dir.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(chroma_dir))

    if rebuild:
        existing = [c.name for c in client.list_collections()]
        if collection_name in existing:
            client.delete_collection(collection_name)

    collection = client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )

    print(f"Generating embeddings via Ollama ({embed_model} @ {ollama_host}) for {len(chunks)} chunks...")
    texts = [c.text for c in chunks]
    embeddings = get_ollama_embeddings(texts, ollama_host=ollama_host, embed_model=embed_model)

    ids = [c.chunk_id for c in chunks]
    metadatas = [
        {
            "doc_id": c.doc_id,
            "title": c.title,
            "radio_model": c.radio_model,
            "category": c.category,
            "doc_type": c.doc_type,
            "fcc_part": c.fcc_part,
            "section_heading": c.section_heading,
            "source_file": c.source_file,
            "source_urls": c.source_urls,
        }
        for c in chunks
    ]

    collection.upsert(ids=ids, documents=texts, embeddings=embeddings, metadatas=metadatas)
    print(f"Indexed {len(chunks)} chunks into ChromaDB collection '{collection_name}' at {chroma_dir}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Chunk curated GMRS docs and index into ChromaDB using Ollama embeddings.")
    parser.add_argument("--export-only", action="store_true", help="Only write data/processed/chunks.jsonl (skip Ollama/ChromaDB).")
    parser.add_argument("--rebuild", action="store_true", help="Drop and rebuild the ChromaDB collection from scratch.")
    parser.add_argument("--include-drafts", action="store_true", help="Include status: draft documents in addition to verified.")
    parser.add_argument("--chunk-size", type=int, default=int(os.getenv("CHUNK_SIZE", "1200")), help="Max characters per chunk.")
    parser.add_argument("--chunk-overlap", type=int, default=int(os.getenv("CHUNK_OVERLAP", "200")), help="Overlap characters.")
    args = parser.parse_args()

    allowed_statuses = {"verified", "draft"} if args.include_drafts else {"verified"}
    chunks = build_chunks(allowed_statuses, chunk_size=args.chunk_size, chunk_overlap=args.chunk_overlap)

    if not chunks:
        print("No eligible curated documents found (need status: verified, or pass --include-drafts).")
        return 1

    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    with PROCESSED_PATH.open("w", encoding="utf-8") as fh:
        for chunk in chunks:
            fh.write(json.dumps(asdict(chunk), ensure_ascii=False) + "\n")

    print(f"Exported {len(chunks)} chunks -> {PROCESSED_PATH.relative_to(REPO_ROOT)}")

    if args.export_only:
        return 0

    ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    embed_model = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
    chroma_dir = REPO_ROOT / os.getenv("CHROMA_DIR", "data/chroma_db")
    collection_name = os.getenv("CHROMA_COLLECTION", "gmrs_radio_kb")

    index_into_chroma(
        chunks=chunks,
        chroma_dir=chroma_dir,
        collection_name=collection_name,
        ollama_host=ollama_host,
        embed_model=embed_model,
        rebuild=args.rebuild,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
