from __future__ import annotations

import logging
from typing import Optional

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

from ..utils.config import get_settings
from ..utils.helpers import utcnow
from .retriever import format_context, format_sources_footer, retrieve_documents

logger = logging.getLogger(__name__)

# ── System prompt -------------------------------------------------------

SYSTEM_PROMPT = """You are a helpful visa and travel document assistant.

Your role is to answer questions about:
- Visa requirements for different countries
- Required documents for visa applications
- Embassy procedures and appointment processes
- Application steps and guidelines
- Processing times and fees

Use the provided context information to answer the user's question. If the
context does not contain enough information, acknowledge that you don't know
rather than making up information.

Always cite the source document names when you reference specific information.
At the end of your response, list the sources you used.

Be concise, accurate, and helpful. Format your response with bullet points
or numbered steps where appropriate."""

QA_PROMPT = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "Context information:\n{context}\n\n---\n\nQuestion: {question}"),
])


# ── LLM factory ---------------------------------------------------------

def _build_llm() -> Optional[BaseChatModel]:
    """Build a ChatOpenAI LLM, or return None when not configured."""
    settings = get_settings()

    if not settings.openai_api_key:
        logger.info(
            "No OPENAI_API_KEY set – RAG chain will use fallback responses"
        )
        return None

    try:
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(
            model=settings.openai_model or "gpt-4o-mini",
            openai_api_key=settings.openai_api_key,
            openai_api_base=settings.openai_base_url or "https://api.openai.com/v1",
            temperature=0.2,
            timeout=60,
        )
        logger.info(
            "LLM initialised (model=%s, base=%s)",
            settings.openai_model,
            settings.openai_base_url,
        )
        return llm
    except Exception:
        logger.exception("Failed to initialise ChatOpenAI")
        return None


# ── RAG pipeline --------------------------------------------------------

_llm_instance: Optional[BaseChatModel] = None


def get_llm() -> Optional[BaseChatModel]:
    """Return cached LLM instance."""
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = _build_llm()
    return _llm_instance


def answer_with_rag(question: str) -> dict:
    """Run the full RAG pipeline: retrieve → augment → generate.

    Returns
    -------
    dict with keys:
        answer   – the generated response text
        sources  – list of source file names used
        chunks   – number of context chunks retrieved
    """
    # 1. Retrieve
    docs = retrieve_documents(question, k=5)
    context = format_context(docs)
    sources = list(
        dict.fromkeys(
            doc.metadata.get("source", "") for doc in docs
        )
    )
    chunk_count = len(docs)

    # 2. Generate (LLM or fallback)
    llm = get_llm()

    if llm is not None:
        try:
            chain = (
                RunnablePassthrough.assign(context=lambda _: context)
                | QA_PROMPT
                | llm
            )
            response = chain.invoke({"question": question})
            answer = response.content.strip()
        except Exception:
            logger.exception("LLM invocation failed – falling back to context-based response")
            answer = _context_fallback_answer(question, context)
    else:
        answer = _context_fallback_answer(question, context)

    # 3. Append source footer
    footer = format_sources_footer(docs)
    if footer:
        answer += footer

    return {
        "answer": answer,
        "sources": [s for s in sources if s],
        "chunks": chunk_count,
    }


def _context_fallback_answer(question: str, context: str) -> str:
    """Produce a response from the context alone when no LLM is available."""
    if not context.strip():
        return (
            "I couldn't find any relevant information in my knowledge base "
            "to answer your question. Please try rephrasing or ask about one "
            "of the countries I have data for: USA, UK, Canada, Schengen area, "
            "or Australia."
        )

    # Parse context into structured document blocks
    blocks = context.split("\n---\n")
    doc_blocks: list[tuple[str, str]] = []
    for block in blocks:
        lines = block.strip().split("\n")
        header = ""
        content_lines: list[str] = []
        for line in lines:
            if line.startswith("[Document"):
                header = line
            elif line.strip():
                content_lines.append(line.strip())
        if content_lines:
            doc_blocks.append((header, "\n".join(content_lines)))

    if not doc_blocks:
        return (
            "I found some relevant documents but couldn't parse them. "
            "Setting OPENAI_API_KEY in your .env file will enable full "
            "AI-powered responses."
        )

    parts: list[str] = [
        "I found the following relevant documents in my knowledge base:\n"
    ]
    for header, content in doc_blocks[:3]:
        # Include the document label and first 300 chars of content
        label = header.split("(Source:")[1].rstrip(")").strip() if "(Source:" in header else "Document"
        snippet = content[:300]
        if len(content) > 300:
            snippet += "…"
        parts.append(f"\n📄 **{label}**\n{snippet}")

    if len(doc_blocks) > 3:
        parts.append(f"\n_… and {len(doc_blocks) - 3} more document(s)_")

    parts.append(
        "\n\n---\n"
        "_For a more complete answer with natural language explanations, "
        "set OPENAI_API_KEY in your .env file._"
    )

    return "\n".join(parts)
