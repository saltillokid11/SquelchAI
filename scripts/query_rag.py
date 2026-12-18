#!/usr/bin/env python3
"""
Query the local GMRS & RF Knowledge Base using ChromaDB retrieval + Ollama Llama generation.

Usage:
    python3 scripts/query_rag.py "What is the max power on GMRS channel 12 vs channel 20?"
    python3 scripts/query_rag.py --radio "Baofeng UV-5R" "How do I program a repeater offset?"
    python3 scripts/query_rag.py --category repeaters "Explain the 141.3 Hz travel tone"
    python3 scripts/query_rag.py --interactive
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

REPO_ROOT = Path(__file__).resolve().parent.parent

RAG_SYSTEM_PROMPT = """You are a professional GMRS, FRS, and RF communications engineer and radio technician.
Answer the user's question accurately using ONLY the retrieved Knowledge Base context below as your primary ground truth.
- Always cite the document title, radio model, and section heading when giving specifications, frequencies, or menu numbers.
- If the retrieved context does not contain a specific menu number, FCC ID, or wattage spec, say so explicitly instead of guessing.
- Clearly distinguish FCC Part 95E legal compliance (GMRS) from Part 97 (Amateur/Ham, e.g., Baofeng UV-5R) whenever relevant.
- Keep answers structured, practical, and directly actionable in the field."""


def embed_query(query: str, ollama_host: str, embed_model: str) -> list[float]:
    import requests

    resp = requests.post(
        f"{ollama_host.rstrip('/')}/api/embed",
        json={"model": embed_model, "input": [query]},
        timeout=60,
    )
    if resp.status_code != 200:
        raise RuntimeError(
            f"Ollama embed error ({resp.status_code}): {resp.text}\n"
            f"Ensure Ollama is running and '{embed_model}' is pulled."
        )
    return resp.json()["embeddings"][0]


def retrieve_chunks(
    query: str,
    chroma_dir: Path,
    collection_name: str,
    ollama_host: str,
    embed_model: str,
    top_k: int,
    radio_filter: str | None = None,
    category_filter: str | None = None,
) -> list[dict[str, Any]]:
    import chromadb

    client = chromadb.PersistentClient(path=str(chroma_dir))
    collection = client.get_collection(name=collection_name)

    where_clauses: list[dict[str, Any]] = []
    if radio_filter:
        where_clauses.append({"radio_model": radio_filter})
    if category_filter:
        where_clauses.append({"category": category_filter})

    where: dict[str, Any] | None = None
    if len(where_clauses) == 1:
        where = where_clauses[0]
    elif len(where_clauses) > 1:
        where = {"$and": where_clauses}

    q_vec = embed_query(query, ollama_host=ollama_host, embed_model=embed_model)
    results = collection.query(
        query_embeddings=[q_vec],
        n_results=top_k,
        where=where,
        include=["documents", "metadatas", "distances"],
    )

    hits: list[dict[str, Any]] = []
    docs = (results.get("documents") or [[]])[0]
    metas = (results.get("metadatas") or [[]])[0]
    dists = (results.get("distances") or [[]])[0]

    for doc, meta, dist in zip(docs, metas, dists):
        hits.append({"text": doc, "metadata": meta or {}, "distance": dist})
    return hits


def stream_ollama_answer(
    query: str,
    hits: list[dict[str, Any]],
    ollama_host: str,
    chat_model: str,
) -> None:
    import requests

    context_blocks = []
    for idx, hit in enumerate(hits, start=1):
        meta = hit["metadata"]
        header = (
            f"--- SOURCE {idx}: {meta.get('title', 'Unknown')} | "
            f"Radio: {meta.get('radio_model', 'General')} | "
            f"Section: {meta.get('section_heading', '')} | "
            f"File: {meta.get('source_file', '')} ---"
        )
        context_blocks.append(f"{header}\n{hit['text']}")

    context_str = "\n\n".join(context_blocks) if context_blocks else "(No matching documents found in knowledge base.)"
    user_prompt = f"Knowledge Base Context:\n\n{context_str}\n\nUser Question:\n{query}"

    payload = {
        "model": chat_model,
        "stream": True,
        "messages": [
            {"role": "system", "content": RAG_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    }

    with requests.post(
        f"{ollama_host.rstrip('/')}/api/chat",
        json=payload,
        stream=True,
        timeout=180,
    ) as resp:
        if resp.status_code != 200:
            raise RuntimeError(
                f"Ollama chat error ({resp.status_code}): {resp.text}\n"
                f"Ensure '{chat_model}' exists (e.g., ollama pull llama3.1:8b)."
            )
        for line in resp.iter_lines(decode_unicode=True):
            if not line:
                continue
            data = json.loads(line)
            token = data.get("message", {}).get("content", "")
            if token:
                print(token, end="", flush=True)
            if data.get("done"):
                break
    print("\n")


def run_single_query(args: argparse.Namespace, question: str) -> None:
    hits = retrieve_chunks(
        query=question,
        chroma_dir=args.chroma_dir,
        collection_name=args.collection,
        ollama_host=args.ollama_host,
        embed_model=args.embed_model,
        top_k=args.top_k,
        radio_filter=args.radio,
        category_filter=args.category,
    )

    print("\nRetrieved Sources:")
    if not hits:
        print("  (none)")
    for idx, hit in enumerate(hits, start=1):
        meta = hit["metadata"]
        score = 1.0 - float(hit["distance"])
        print(
            f"  [{idx}] sim={score:.3f} | {meta.get('radio_model', 'General')} | "
            f"{meta.get('section_heading', '')} ({meta.get('source_file', '')})"
        )

    print(f"\nAnswer ({args.model}):\n" + "-" * 60)
    stream_ollama_answer(
        query=question,
        hits=hits,
        ollama_host=args.ollama_host,
        chat_model=args.model,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Query the local GMRS & RF RAG using Ollama.")
    parser.add_argument("question", nargs="?", help="Question to ask the local radio expert.")
    parser.add_argument("--interactive", "-i", action="store_true", help="Start an interactive Q&A session.")
    parser.add_argument("--radio", type=str, default=None, help="Filter retrieval to a specific radio_model.")
    parser.add_argument("--category", type=str, default=None, help="Filter retrieval to a specific category.")
    parser.add_argument("--top-k", type=int, default=int(os.getenv("TOP_K", "6")), help="Number of chunks to retrieve.")
    parser.add_argument("--model", type=str, default=os.getenv("OLLAMA_CHAT_MODEL", "llama3.1:8b"), help="Ollama chat model.")
    parser.add_argument("--embed-model", type=str, default=os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text"), help="Ollama embedding model.")
    parser.add_argument("--ollama-host", type=str, default=os.getenv("OLLAMA_HOST", "http://localhost:11434"), help="Ollama base URL.")
    parser.add_argument("--chroma-dir", type=Path, default=REPO_ROOT / os.getenv("CHROMA_DIR", "data/chroma_db"), help="ChromaDB directory.")
    parser.add_argument("--collection", type=str, default=os.getenv("CHROMA_COLLECTION", "gmrs_radio_kb"), help="ChromaDB collection name.")
    args = parser.parse_args()

    try:
        import chromadb  # noqa: F401
        import requests  # noqa: F401
    except ImportError as exc:
        print(f"Error: Missing dependency ({exc}). Install with: pip install -r requirements.txt", file=sys.stderr)
        return 1

    if args.interactive:
        print(f"GMRS & RF Local RAG Expert (model={args.model}, embed={args.embed_model})")
        print("Type your question and press Enter. Type 'exit' or 'quit' to stop.\n")
        while True:
            try:
                q = input("radio-expert> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting.")
                break
            if not q:
                continue
            if q.lower() in {"exit", "quit", "q"}:
                break
            run_single_query(args, q)
        return 0

    if not args.question:
        parser.print_help()
        return 1

    run_single_query(args, args.question)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
