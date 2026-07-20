from __future__ import annotations

import logging
from typing import Optional

from langchain_core.embeddings import Embeddings
from langchain_openai import OpenAIEmbeddings

from ..utils.config import get_settings

logger = logging.getLogger(__name__)

_embeddings_instance: Embeddings | None = None


def get_embeddings() -> Embeddings:
    """Return a singleton ``Embeddings`` instance.

    Priority:
    1. ``OpenAIEmbeddings`` when ``OPENAI_API_KEY`` is set
    2. ``OllamaEmbeddings`` when Ollama server is running (``ollama`` installed)
    3. Deterministic hash-based fallback for testing / local dev
    """
    global _embeddings_instance
    if _embeddings_instance is not None:
        return _embeddings_instance

    settings = get_settings()

    if settings.openai_api_key:
        logger.info("Using OpenAI embeddings (model: text-embedding-3-small)")
        _embeddings_instance = OpenAIEmbeddings(
            model="text-embedding-3-small",
            openai_api_key=settings.openai_api_key,
            openai_api_base=settings.openai_base_url,
        )
    else:
        _embeddings_instance = _try_ollama() or _FallbackEmbeddings()

    return _embeddings_instance


def _try_ollama() -> Optional[Embeddings]:
    """Attempt to create an OllamaEmbeddings instance (returns None on failure)."""
    try:
        from langchain_community.embeddings import OllamaEmbeddings

        emb = OllamaEmbeddings(model="nomic-embed-text")
        # Probe whether the server is reachable
        emb.embed_query("ping")
        logger.info("Using local Ollama embeddings (model: nomic-embed-text)")
        return emb
    except Exception:
        logger.info(
            "Ollama not available – falling back to hash-based embeddings "
            "(set OPENAI_API_KEY in .env for production)"
        )
        return None


# ── offline fallback (for CI / local dev without any LLM provider) ────────

class _FallbackEmbeddings(Embeddings):
    """Deterministic pseudo-embeddings based on hashing.

    **Not suitable for production.**  Only used so the ingestion pipeline
    can be tested end-to-end without any external service.
    """

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._hash(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._hash(text)

    @staticmethod
    def _hash(text: str) -> list[float]:
        import hashlib

        h = hashlib.sha256(text.encode()).hexdigest()
        return [int(c, 16) / 7.5 - 1 for c in h[:64]]
