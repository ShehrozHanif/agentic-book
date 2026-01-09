"""
RAG Agent - Constitution II

Retrieves only book passages and book-derived metadata.
Per spec: "External sources blocked."
"""

import logging
from typing import Optional

from src.agents.base import AgentContext, AgentResponse, BaseAgent
from src.router.intent_types import ContextType, IntentType
from src.services.book_loader import book_loader

logger = logging.getLogger(__name__)


class RAGAgent(BaseAgent):
    """
    Agent for retrieving book content.

    Responsibilities:
    - Retrieve relevant book passages for questions
    - Enforce book-only content constraint
    - Support chapter-level and section-level retrieval

    Per Constitution II:
    - RAG Agent retrieves only book content
    - External sources are BLOCKED
    - Book-derived metadata is allowed
    """

    def __init__(self):
        super().__init__("rag")

    async def process(self, context: AgentContext) -> AgentResponse:
        """
        Retrieve relevant book content for the query.

        For highlighted context: NO retrieval (use highlighted text only)
        For chapter context: Retrieve from specific chapter
        For no context: Search across book
        """
        intent = context.intent

        # For highlighted context, RAG should NOT be invoked
        # Per Constitution IX: highlighted text takes precedence
        if intent.context_type == ContextType.HIGHLIGHTED:
            logger.info("RAG skipped - highlighted context takes precedence")
            return self._create_response(
                content=context.highlighted_text or "",
                success=True,
                sources=["highlighted_text"],
            )

        # For chapter context, retrieve from specific chapter
        if intent.context_type == ContextType.CHAPTER and context.chapter_id:
            return await self._retrieve_from_chapter(context)

        # For no specific context, search across book
        return await self._search_book(context)

    def can_handle(self, context: AgentContext) -> bool:
        """Check if RAG should handle this context."""
        # RAG should NOT handle highlighted context
        if context.intent.context_type == ContextType.HIGHLIGHTED:
            return False
        return True

    async def _retrieve_from_chapter(self, context: AgentContext) -> AgentResponse:
        """Retrieve content from a specific chapter."""
        chapter = book_loader.get_chapter(context.chapter_id)

        if not chapter:
            return self._create_response(
                content="",
                success=False,
                sources=[],
            )

        # Search within chapter for relevant content
        query = context.message
        results = book_loader.search_content(
            query=query,
            chapter_id=context.chapter_id,
            limit=3,
        )

        if results:
            # Combine relevant snippets
            content = self._format_search_results(results)
            sources = [r.get("chapter_id", "") for r in results]
        else:
            # Fall back to chapter content
            content = chapter.content_text[:2000]  # Limit for context window
            sources = [chapter.chapter_id]

        return self._create_response(
            content=content,
            success=True,
            sources=sources,
        )

    async def _search_book(self, context: AgentContext) -> AgentResponse:
        """Search across the entire book."""
        query = context.message
        results = book_loader.search_content(query=query, limit=5)

        if not results:
            # No relevant content found
            return self._create_response(
                content="",
                success=False,
                sources=[],
            )

        content = self._format_search_results(results)
        sources = list(set(r.get("chapter_id", "") for r in results))

        return self._create_response(
            content=content,
            success=True,
            sources=sources,
        )

    def _format_search_results(self, results: list[dict]) -> str:
        """Format search results into context string."""
        formatted = []
        for i, result in enumerate(results, 1):
            chapter_title = result.get("chapter_title", "Unknown Chapter")
            snippet = result.get("snippet", "")
            formatted.append(f"[{i}] From {chapter_title}:\n{snippet}")

        return "\n\n".join(formatted)

    async def retrieve_term_definition(self, term: str) -> Optional[dict]:
        """
        Retrieve a term definition from the book.

        Per FR-007: Returns book's definition only.
        """
        term_obj = book_loader.get_term(term)
        if not term_obj:
            return None

        return {
            "term": term_obj.term,
            "definition": term_obj.definition,
            "chapter_refs": term_obj.chapter_refs,
            "source": "book_term_index",
        }


# Singleton instance
rag_agent = RAGAgent()


def get_rag_agent() -> RAGAgent:
    """Get the RAG agent instance."""
    return rag_agent
