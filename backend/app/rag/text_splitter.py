from __future__ import annotations

import logging
from typing import Sequence

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

logger = logging.getLogger(__name__)

# ── defaults tuned for visa/travel documents ─────────────────────────────
DEFAULT_CHUNK_SIZE = 1000       # characters
DEFAULT_CHUNK_OVERLAP = 200     # characters
SEPARATORS = [
    "\n\n",     # double-newline (paragraph breaks)
    "\n",       # single newline (line breaks)
    ". ",       # sentence boundary
    " ",        # word boundary
    "",         # character fallback
]


def get_text_splitter(
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> RecursiveCharacterTextSplitter:
    """Return a ``RecursiveCharacterTextSplitter`` configured for document ingestion."""
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=SEPARATORS,
        length_function=len,
        is_separator_regex=False,
    )


def split_documents(
    documents: Sequence[Document],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[Document]:
    """Split a list of LangChain Documents into smaller chunks.

    Each chunk retains the metadata of its parent document and gains an
    additional ``chunk_index`` field for provenance.
    """
    splitter = get_text_splitter(chunk_size, chunk_overlap)
    chunks = splitter.split_documents(list(documents))

    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_index"] = i

    logger.info(
        "Split %d document(s) into %d chunk(s) "
        "(size=%d, overlap=%d)",
        len(documents),
        len(chunks),
        chunk_size,
        chunk_overlap,
    )
    return chunks
