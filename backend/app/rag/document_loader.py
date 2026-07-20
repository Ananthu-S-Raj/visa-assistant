from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Sequence

from langchain_core.documents import Document
from langchain_community.document_loaders import (
    DirectoryLoader,
    TextLoader,
    JSONLoader,
    PyPDFLoader,
)

logger = logging.getLogger(__name__)

# ── supported file patterns ──────────────────────────────────────────────
_LOADER_MAP: dict[str, type] = {
    ".txt": TextLoader,
    ".pdf": PyPDFLoader,
}


def _json_loader_kwargs(jpath: str = ".sections[]") -> dict:
    """Return kwargs for JSONLoader so it extracts nested ``sections``."""
    return {
        "jq_schema": jpath,
        "text_content": False,
    }


def _make_json_loader(path: str | Path) -> JSONLoader:
    """Build a JSONLoader that extracts the ``sections`` array by default."""
    return JSONLoader(
        file_path=str(path),
        **_json_loader_kwargs(),
    )


def load_file(path: str | Path) -> list[Document]:
    """Load a single file and return a list of LangChain Documents."""
    p = Path(path)
    suffix = p.suffix.lower()

    if suffix == ".json":
        loader: object = _make_json_loader(p)
    elif suffix in _LOADER_MAP:
        loader = _LOADER_MAP[suffix](str(p))  # type: ignore[assignment]
    else:
        logger.warning("Skipping unsupported file type: %s", p)
        return []

    try:
        docs = loader.load()  # type: ignore[union-attr]
    except Exception:
        logger.exception("Failed to load %s", p)
        return []

    # Inject source metadata
    for doc in docs:
        doc.metadata.setdefault("source", str(p))
        doc.metadata.setdefault("file_name", p.name)
        doc.metadata.setdefault("file_type", suffix.lstrip("."))

    logger.info("Loaded %d document(s) from %s", len(docs), p)
    return docs


def load_directory(
    directory: str | Path,
    glob: str = "**/*",
    exclude_patterns: Sequence[str] | None = None,
) -> list[Document]:
    """Recursively load every supported file in *directory*."""
    d = Path(directory)
    if not d.is_dir():
        raise FileNotFoundError(f"Directory not found: {d}")

    exclude = set(exclude_patterns or [])
    exclude.add("**/__pycache__")
    exclude.add("**/.gitkeep")

    all_docs: list[Document] = []

    for file_path in sorted(d.rglob(glob)):
        if any(file_path.match(exc) for exc in exclude):
            continue
        if file_path.suffix.lower() not in (_LOADER_MAP.keys() | {".json"}):
            continue
        all_docs.extend(load_file(file_path))

    logger.info(
        "Loaded %d total document(s) from directory %s", len(all_docs), d
    )
    return all_docs


def load_all_documents(data_dir: str | Path | None = None) -> list[Document]:
    """Convenience: load every supported file under the ``data/`` folder."""
    if data_dir is None:
        data_dir = Path(__file__).resolve().parents[3] / "data"
    return load_directory(data_dir)
