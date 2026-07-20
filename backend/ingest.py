#!/usr/bin/env python3
"""
Ingest pipeline for the Visa Assistant RAG system.

Usage
-----
    python ingest.py                          # full default pipeline
    python ingest.py --dry-run                # show what would be processed
    python ingest.py --chunk-size 800         # custom chunk size
    python ingest.py --collection visa_docs   # custom collection name
    python ingest.py --recreate               # drop & recreate collection

Flow
----
    1. Load raw documents from the ``data/`` directory.
    2. Split them into chunks.
    3. Generate embeddings via OpenAI / Ollama / fallback.
    4. Store vectors in ChromaDB.
"""

from __future__ import annotations

import argparse
import logging
import sys
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)
logger = logging.getLogger("ingest")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Scan and print document info without storing anything.",
    )
    parser.add_argument(
        "--data-dir",
        default=None,
        help="Path to the data directory (default: ../data).",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=1000,
        help="Character size for each text chunk (default: 1000).",
    )
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=200,
        help="Overlap between consecutive chunks (default: 200).",
    )
    parser.add_argument(
        "--collection",
        default="visa_docs",
        help="ChromaDB collection name (default: visa_docs).",
    )
    parser.add_argument(
        "--recreate",
        action="store_true",
        help="Drop the collection before re-indexing.",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=100,
        help="Number of documents per ChromaDB batch (default: 100).",
    )
    return parser.parse_args(argv)


def _report(msg: str) -> None:
    """Simple spinner‑friendly log."""
    logger.info(msg)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    from app.rag.document_loader import load_all_documents
    from app.rag.text_splitter import split_documents
    from app.rag.vector_store import add_documents, clear_collection

    # ── 1. Load ────────────────────────────────────────────────────────
    _report("Loading documents...")
    t0 = time.perf_counter()
    docs = load_all_documents(args.data_dir)
    elapsed = time.perf_counter() - t0
    _report(f"Loaded {len(docs)} raw document(s) in {elapsed:.2f}s")

    if not docs:
        logger.warning("No documents found – nothing to ingest.")
        return 0

    if args.dry_run:
        # Show document provenance
        for d in docs:
            src = d.metadata.get("source", "?")
            _report(f"  [raw] {d.page_content[:80]}…  <-  {src}")
        return 0

    # ── 2. Split ────────────────────────────────────────────────────────
    _report("Splitting into chunks...")
    t0 = time.perf_counter()
    chunks = split_documents(docs, args.chunk_size, args.chunk_overlap)
    elapsed = time.perf_counter() - t0
    _report(
        f"Created {len(chunks)} chunk(s) from {len(docs)} document(s) "
        f"in {elapsed:.2f}s"
    )

    # ── 3. Re-create collection if requested ───────────────────────────
    if args.recreate:
        _report(f"Re-creating collection '{args.collection}'...")
        clear_collection(args.collection)

    # ── 4. Store vectors ───────────────────────────────────────────────
    _report("Storing vectors...")
    t0 = time.perf_counter()
    count = add_documents(chunks, args.collection, args.batch_size)
    elapsed = time.perf_counter() - t0
    _report(
        f"Successfully stored {count} chunk(s) in collection "
        f"'{args.collection}' ({elapsed:.2f}s)"
    )

    _report("Ingestion complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
