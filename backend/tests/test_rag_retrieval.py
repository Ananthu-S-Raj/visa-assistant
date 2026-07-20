"""Tests for the RAG retrieval pipeline."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from langchain_core.documents import Document

from app.rag.embeddings import _FallbackEmbeddings, get_embeddings
from app.rag.text_splitter import (
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
    get_text_splitter,
    split_documents,
)
from app.rag.retriever import (
    _short_source,
    format_context,
    format_sources_footer,
    retrieve_documents,
)
from app.rag.document_loader import load_file, load_directory
from tests.sample_data.test_fixtures import SAMPLE_DOCUMENTS


# ── Embeddings ──────────────────────────────────────────────────────────


class TestFallbackEmbeddings:
    def test_embed_query_returns_list_of_floats(self):
        emb = _FallbackEmbeddings()
        result = emb.embed_query("hello world")
        assert isinstance(result, list)
        assert all(isinstance(x, float) for x in result)
        assert len(result) == 64

    def test_embed_documents_returns_list(self):
        emb = _FallbackEmbeddings()
        results = emb.embed_documents(["doc one", "doc two"])
        assert len(results) == 2
        assert all(len(v) == 64 for v in results)

    def test_deterministic_output(self):
        emb = _FallbackEmbeddings()
        a = emb.embed_query("test input")
        b = emb.embed_query("test input")
        assert a == b

    def test_different_inputs_produce_different_embeddings(self):
        emb = _FallbackEmbeddings()
        a = emb.embed_query("alpha")
        b = emb.embed_query("beta")
        assert a != b

    @patch("app.rag.embeddings.get_settings")
    def test_get_embeddings_fallback_when_no_key(self, mock_settings):
        mock_settings.return_value = MagicMock(openai_api_key="")
        from app.rag import embeddings as emb_mod
        emb_mod._embeddings_instance = None
        result = get_embeddings()
        assert isinstance(result, _FallbackEmbeddings)
        emb_mod._embeddings_instance = None


# ── Text Splitter ───────────────────────────────────────────────────────


class TestTextSplitter:
    def test_get_text_splitter_defaults(self):
        splitter = get_text_splitter()
        assert splitter._chunk_size == DEFAULT_CHUNK_SIZE
        assert splitter._chunk_overlap == DEFAULT_CHUNK_OVERLAP

    def test_get_text_splitter_custom(self):
        splitter = get_text_splitter(chunk_size=500, chunk_overlap=50)
        assert splitter._chunk_size == 500
        assert splitter._chunk_overlap == 50

    def test_split_documents(self):
        docs = [
            Document(
                page_content="A" * 2000 + "\n\n" + "B" * 2000,
                metadata={"source": "test.txt"},
            )
        ]
        chunks = split_documents(docs, chunk_size=1000, chunk_overlap=200)
        assert len(chunks) > 1
        for i, chunk in enumerate(chunks):
            assert chunk.metadata.get("chunk_index") == i

    def test_split_single_short_doc(self):
        docs = [Document(page_content="Short text.", metadata={"source": "s.txt"})]
        chunks = split_documents(docs)
        assert len(chunks) >= 1
        assert chunks[0].metadata["chunk_index"] == 0

    def test_split_preserves_metadata(self):
        docs = [
            Document(
                page_content="Content " * 500,
                metadata={"source": "x.txt", "file_name": "x.txt", "custom": True},
            )
        ]
        chunks = split_documents(docs, chunk_size=500, chunk_overlap=100)
        for chunk in chunks:
            assert chunk.metadata["source"] == "x.txt"
            assert chunk.metadata["file_name"] == "x.txt"
            assert chunk.metadata["custom"] is True


# ── Document Loader ────────────────────────────────────────────────────


class TestDocumentLoader:
    def test_load_txt_file(self, tmp_path):
        f = tmp_path / "test.txt"
        f.write_text("Hello world\nSecond line")
        docs = load_file(f)
        assert len(docs) >= 1
        assert "Hello world" in docs[0].page_content
        assert docs[0].metadata["file_type"] == "txt"

    def test_load_json_file(self, tmp_path):
        import json

        f = tmp_path / "test.json"
        f.write_text(json.dumps({"sections": [{"content": "Section one"}, {"content": "Section two"}]}))
        docs = load_file(f)
        assert len(docs) >= 1
        assert docs[0].metadata["file_type"] == "json"

    def test_load_unsupported_file_returns_empty(self, tmp_path):
        f = tmp_path / "data.xyz"
        f.write_text("binary content")
        docs = load_file(f)
        assert docs == []

    def test_load_directory(self, tmp_path):
        (tmp_path / "a.txt").write_text("Document A content")
        (tmp_path / "b.txt").write_text("Document B content")
        docs = load_directory(tmp_path)
        assert len(docs) >= 2

    def test_load_directory_excludes_gitkeep(self, tmp_path):
        (tmp_path / "a.txt").write_text("Content")
        (tmp_path / ".gitkeep").touch()
        docs = load_directory(tmp_path)
        assert len(docs) == 1

    def test_load_directory_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_directory("/nonexistent/path/abc123")


# ── Retriever ──────────────────────────────────────────────────────────


class TestRetrieverHelpers:
    def test_short_source_with_path(self):
        assert _short_source("/data/usa_tourist/visa_requirements.txt") == "usa_tourist/visa_requirements"

    def test_short_source_without_parent(self):
        assert _short_source("/data/file.txt") == "file"

    def test_short_source_none(self):
        assert _short_source(None) == "unknown"

    def test_short_source_empty(self):
        assert _short_source("") == "unknown"


class TestFormatContext:
    def test_format_single_document(self):
        docs = [Document(page_content="Visa info here.", metadata={"source": "/data/us/visa.txt"})]
        ctx = format_context(docs)
        assert "Visa info here." in ctx
        assert "[Document 1]" in ctx
        assert "Source:" in ctx

    def test_format_multiple_documents(self):
        docs = [
            Document(page_content="First doc", metadata={"source": "/data/a.txt"}),
            Document(page_content="Second doc", metadata={"source": "/data/b.txt"}),
        ]
        ctx = format_context(docs)
        assert "[Document 1]" in ctx
        assert "[Document 2]" in ctx
        assert "First doc" in ctx
        assert "Second doc" in ctx

    def test_format_empty_list(self):
        ctx = format_context([])
        assert "Retrieved 0 relevant document(s)" in ctx

    def test_format_long_content_truncated(self):
        long_content = "x" * 3000
        docs = [Document(page_content=long_content, metadata={"source": "test.txt"})]
        ctx = format_context(docs)
        assert "…" in ctx


class TestFormatSourcesFooter:
    def test_single_source(self):
        docs = [Document(page_content="x", metadata={"source": "/data/us/visa.txt"})]
        footer = format_sources_footer(docs)
        assert "Source:" in footer

    def test_multiple_sources(self):
        docs = [
            Document(page_content="x", metadata={"source": "/data/a.txt"}),
            Document(page_content="y", metadata={"source": "/data/b.txt"}),
        ]
        footer = format_sources_footer(docs)
        assert "Sources:" in footer

    def test_empty_documents(self):
        footer = format_sources_footer([])
        assert footer == ""


# ── Vector Store (unit tests with mocking) ─────────────────────────────


class TestVectorStore:
    @patch("app.rag.vector_store.get_embeddings")
    @patch("chromadb.PersistentClient")
    def test_get_vector_store_creates_collection(self, mock_chroma, mock_emb):
        from app.rag import vector_store as vs_mod

        vs_mod._vector_store = None
        mock_emb.return_value = _FallbackEmbeddings()
        mock_client = MagicMock()
        mock_chroma.return_value = mock_client
        mock_collection = MagicMock()
        mock_collection.count.return_value = 0
        mock_client.get_or_create_collection.return_value = mock_collection

        with patch("app.rag.vector_store.Chroma") as mock_chroma_cls:
            mock_store = MagicMock()
            mock_chroma_cls.return_value = mock_store
            store = vs_mod.get_vector_store("test_collection")
            assert store is not None
        vs_mod._vector_store = None

    def test_add_documents_returns_count(self):
        from app.rag import vector_store as vs_mod

        mock_store = MagicMock()
        mock_store._collection.count.return_value = 3
        docs = [
            Document(page_content="a", metadata={}),
            Document(page_content="b", metadata={}),
            Document(page_content="c", metadata={}),
        ]
        with patch.object(vs_mod, "get_vector_store", return_value=mock_store):
            count = vs_mod.add_documents(docs, batch_size=2)
            assert count == 3
            assert mock_store.add_documents.call_count == 2


# ── RAG Chain ──────────────────────────────────────────────────────────


class TestRAGChain:
    @patch("app.rag.rag_chain.get_settings")
    def test_build_llm_returns_none_without_key(self, mock_settings):
        mock_settings.return_value = MagicMock(openai_api_key="")
        from app.rag.rag_chain import _build_llm

        assert _build_llm() is None
