from __future__ import annotations

import logging
from pathlib import Path

import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from ..utils.config import get_settings
from .embeddings import get_embeddings

logger = logging.getLogger(__name__)

_vector_store: Chroma | None = None


def _resolve_persist_dir() -> str:
    settings = get_settings()
    p = Path(settings.chroma_persist_dir)
    if not p.is_absolute():
        p = Path(__file__).resolve().parents[3] / p
    p.mkdir(parents=True, exist_ok=True)
    return str(p)


def get_vector_store(collection_name: str = "visa_docs") -> Chroma:
    """Return (or create) a persistent Chroma vector store."""
    global _vector_store
    if _vector_store is not None:
        return _vector_store

    persist_dir = _resolve_persist_dir()
    logger.info("ChromaDB persist directory: %s", persist_dir)

    embeddings = get_embeddings()

    client = chromadb.PersistentClient(
        path=persist_dir,
        settings=ChromaSettings(anonymized_telemetry=False),
    )

    _vector_store = Chroma(
        client=client,
        collection_name=collection_name,
        embedding_function=embeddings,
    )

    logger.info(
        "Vector store ready – %d documents in collection '%s'",
        _vector_store._collection.count(),
        collection_name,
    )
    return _vector_store


def add_documents(
    documents: list[Document],
    collection_name: str = "visa_docs",
    batch_size: int = 100,
) -> int:
    """Add documents to the vector store in batches. Returns count added."""
    store = get_vector_store(collection_name)
    total = len(documents)

    for i in range(0, total, batch_size):
        batch = documents[i : i + batch_size]
        store.add_documents(batch)
        logger.info(
            "Added batch %d/%d (%d documents)",
            i // batch_size + 1,
            (total + batch_size - 1) // batch_size,
            len(batch),
        )

    final_count = store._collection.count()
    logger.info("Vector store now contains %d documents", final_count)
    return total


def query(
    question: str,
    k: int = 4,
    collection_name: str = "visa_docs",
) -> list[Document]:
    """Run a similarity search against the vector store."""
    store = get_vector_store(collection_name)
    results = store.similarity_search(question, k=k)
    logger.info("Query '%s' returned %d result(s)", question[:60], len(results))
    return results


def clear_collection(collection_name: str = "visa_docs") -> None:
    """Delete and recreate the collection (useful for re-indexing)."""
    settings = get_settings()
    p = Path(settings.chroma_persist_dir)
    if not p.is_absolute():
        p = Path(__file__).resolve().parents[3] / p

    client = chromadb.PersistentClient(
        path=str(p),
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    try:
        client.delete_collection(collection_name)
        logger.info("Deleted collection '%s'", collection_name)
    except (ValueError, chromadb.errors.NotFoundError):
        pass

    global _vector_store
    _vector_store = None
