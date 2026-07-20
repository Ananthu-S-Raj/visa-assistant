from __future__ import annotations

import logging
from pathlib import Path
from typing import Sequence

from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_core.vectorstores import VectorStoreRetriever

from .vector_store import get_vector_store, query as vector_query

logger = logging.getLogger(__name__)

_DEFAULT_K = 5


def _short_source(path: str | None) -> str:
    """Return the file name from a full path for compact source display."""
    if not path:
        return "unknown"
    stem = Path(path).stem
    parent = Path(path).parent.stem if Path(path).parent.stem != "data" else ""
    return f"{parent}/{stem}" if parent else stem


# ── Low-level retriever ------------------------------------------------

def retrieve_documents(
    question: str,
    k: int = _DEFAULT_K,
    collection_name: str = "visa_docs",
) -> list[Document]:
    """Run similarity search against ChromaDB and return ranked documents."""
    return vector_query(question, k=k, collection_name=collection_name)


# ── LangChain retriever object (for use in LCEL chains) ----------------

def get_retriever(
    k: int = _DEFAULT_K,
    collection_name: str = "visa_docs",
) -> BaseRetriever:
    """Return a LangChain ``BaseRetriever`` bound to the Chroma collection."""
    store = get_vector_store(collection_name)
    return store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k},
    )


# ── Context formatting -------------------------------------------------

def format_context(documents: Sequence[Document]) -> str:
    """Format a list of retrieved documents into a single context string.

    Each document is prefixed with a ``[Source: …]`` tag that the LLM will
    reproduce in its answer so the user can see where the information came
    from.
    """
    parts: list[str] = []
    seen_sources: set[str] = set()

    for i, doc in enumerate(documents, 1):
        source = doc.metadata.get("source", "")
        source_name = _short_source(source)
        seen_sources.add(source_name)

        content = doc.page_content.strip()
        # Trim very long chunks to keep the prompt window manageable
        if len(content) > 2000:
            content = content[:2000] + "…"

        parts.append(f"[Document {i}] (Source: {source_name})\n{content}")

    header = (
        "You are answering based on the following visa and travel document "
        "information. At the end of your answer, list the sources you used.\n\n"
        f"Retrieved {len(documents)} relevant document(s) from "
        f"{len(seen_sources)} source(s):\n"
    )

    return header + "\n\n---\n\n".join(parts)


def format_sources_footer(documents: Sequence[Document]) -> str:
    """Build the list of source references shown after the answer."""
    seen: dict[str, str] = {}
    for doc in documents:
        src = doc.metadata.get("source", "")
        name = _short_source(src)
        seen[name] = name
    if not seen:
        return ""
    names = sorted(seen)
    if len(names) == 1:
        return f"\n\n_Source: {names[0]}_"
    return "\n\n_Sources:_ " + ", ".join(f"_{n}_" for n in names)
