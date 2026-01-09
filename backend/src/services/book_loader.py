"""
Book Content Loader Service

Loads and indexes book content for retrieval.
Hackathon scope: Single textbook, single edition.
"""

import json
import logging
from pathlib import Path
from typing import Optional

from src.config import settings
from src.models.book_content import BookContent, BookMetadata
from src.models.chapter import Chapter, ChapterSummary, Section
from src.models.term import Term, TermDefinition

logger = logging.getLogger(__name__)


class BookLoader:
    """
    Service for loading and managing book content.

    Responsibilities:
    - Load book content from storage
    - Index chapters and terms
    - Provide retrieval methods for agents
    """

    def __init__(self):
        self._book: Optional[BookContent] = None
        self._chapters: dict[str, Chapter] = {}
        self._terms: dict[str, Term] = {}
        self._term_index: dict[str, str] = {}  # lowercase term -> term_id

    @property
    def is_loaded(self) -> bool:
        """Check if book content is loaded."""
        return self._book is not None

    def get_book_metadata(self) -> Optional[BookMetadata]:
        """Get book metadata."""
        if not self._book:
            return None
        return BookMetadata.from_book(self._book)

    def get_chapter(self, chapter_id: str) -> Optional[Chapter]:
        """Get a chapter by ID."""
        return self._chapters.get(chapter_id)

    def get_chapter_by_order(self, order: int) -> Optional[Chapter]:
        """Get a chapter by its order number."""
        for chapter in self._chapters.values():
            if chapter.order == order:
                return chapter
        return None

    def list_chapters(self) -> list[ChapterSummary]:
        """List all chapters as summaries."""
        chapters = sorted(self._chapters.values(), key=lambda c: c.order)
        return [ChapterSummary.from_chapter(c) for c in chapters]

    def get_term(self, term: str) -> Optional[Term]:
        """
        Look up a term (case-insensitive).

        Per FR-007: Returns book's definition only.
        """
        term_lower = term.lower().strip()
        term_id = self._term_index.get(term_lower)
        if term_id:
            return self._terms.get(term_id)
        return None

    def search_terms(self, query: str, limit: int = 10) -> list[Term]:
        """Search for terms matching a query."""
        query_lower = query.lower()
        matches = []
        for term in self._terms.values():
            if query_lower in term.term.lower():
                matches.append(term)
            if len(matches) >= limit:
                break
        return matches

    def search_content(
        self,
        query: str,
        chapter_id: Optional[str] = None,
        limit: int = 5,
    ) -> list[dict]:
        """
        Search book content for relevant passages.

        Simple keyword-based search for hackathon.
        """
        results = []
        query_lower = query.lower()

        chapters_to_search = (
            [self._chapters[chapter_id]]
            if chapter_id and chapter_id in self._chapters
            else self._chapters.values()
        )

        for chapter in chapters_to_search:
            # Search in chapter content
            if query_lower in chapter.content_text.lower():
                # Extract relevant snippet
                idx = chapter.content_text.lower().find(query_lower)
                start = max(0, idx - 100)
                end = min(len(chapter.content_text), idx + 200)
                snippet = chapter.content_text[start:end]

                results.append(
                    {
                        "chapter_id": chapter.chapter_id,
                        "chapter_title": chapter.title,
                        "snippet": f"...{snippet}...",
                        "relevance": 0.8,
                    }
                )

            # Search in sections
            for section in chapter.sections:
                if query_lower in section.content_text.lower():
                    idx = section.content_text.lower().find(query_lower)
                    start = max(0, idx - 100)
                    end = min(len(section.content_text), idx + 200)
                    snippet = section.content_text[start:end]

                    results.append(
                        {
                            "chapter_id": chapter.chapter_id,
                            "section_id": section.section_id,
                            "section_title": section.title,
                            "snippet": f"...{snippet}...",
                            "relevance": 0.7,
                        }
                    )

            if len(results) >= limit:
                break

        return results[:limit]

    def load_from_directory(self, path: Optional[str] = None) -> bool:
        """
        Load book content from a directory.

        Expected structure:
        - book.json: Book metadata
        - chapters/: Chapter files
        - terms.json: Term index
        """
        content_path = Path(path or settings.book_content_path)

        if not content_path.exists():
            logger.warning(f"Book content path does not exist: {content_path}")
            return self._load_demo_content()

        try:
            # Load book metadata
            book_file = content_path / "book.json"
            if book_file.exists():
                with open(book_file) as f:
                    book_data = json.load(f)
                    self._book = BookContent(**book_data)

            # Load chapters
            chapters_dir = content_path / "chapters"
            if chapters_dir.exists():
                for chapter_file in sorted(chapters_dir.glob("*.json")):
                    with open(chapter_file) as f:
                        chapter_data = json.load(f)
                        chapter = Chapter(**chapter_data)
                        self._chapters[chapter.chapter_id] = chapter

            # Load terms
            terms_file = content_path / "terms.json"
            if terms_file.exists():
                with open(terms_file) as f:
                    terms_data = json.load(f)
                    for term_data in terms_data:
                        term = Term(**term_data)
                        self._terms[term.term_id] = term
                        self._term_index[term.term.lower()] = term.term_id

            # Update counts
            if self._book:
                self._book.chapter_count = len(self._chapters)
                self._book.term_count = len(self._terms)

            logger.info(
                f"Loaded book: {len(self._chapters)} chapters, {len(self._terms)} terms"
            )
            return True

        except Exception as e:
            logger.error(f"Failed to load book content: {e}")
            return self._load_demo_content()

    def _load_demo_content(self) -> bool:
        """Load demo content for hackathon."""
        logger.info("Loading demo book content")

        # Create demo book
        self._book = BookContent(
            book_id=settings.book_id,
            title=settings.book_title,
            edition=settings.book_edition,
        )

        # Create demo chapter
        demo_chapter = Chapter(
            chapter_id="chapter_004",
            book_id=self._book.book_id,
            title="Neural Network Architectures",
            order=4,
            content_text="""4.1 Introduction to Neural Networks

A neural network is a computational model inspired by the structure and function of biological neural networks. The fundamental unit is the artificial neuron, which receives inputs, applies weights, and produces an output through an activation function.

4.2 Feedforward Networks

In a feedforward network, information flows in one direction from input to output without cycles. Each layer transforms its input and passes the result to the next layer.

4.3 Activation Functions

The chapter explains several activation functions including sigmoid, ReLU, and tanh, describing their mathematical properties and appropriate use cases.

4.4 Training and Backpropagation

Backpropagation is the primary algorithm for training neural networks. It computes gradients and updates weights through the chain rule of calculus.""",
            sections=[
                Section(
                    section_id="ch4-s1",
                    chapter_id="chapter_004",
                    title="Introduction to Neural Networks",
                    order=1,
                    content_text="A neural network is a computational model inspired by the structure and function of biological neural networks. The fundamental unit is the artificial neuron, which receives inputs, applies weights, and produces an output through an activation function.",
                ),
                Section(
                    section_id="ch4-s2",
                    chapter_id="chapter_004",
                    title="Feedforward Networks",
                    order=2,
                    content_text="In a feedforward network, information flows in one direction from input to output without cycles. Each layer transforms its input and passes the result to the next layer.",
                ),
            ],
        )
        self._chapters[demo_chapter.chapter_id] = demo_chapter

        # Create demo terms
        demo_terms = [
            Term(
                term_id="term_neural_network",
                book_id=self._book.book_id,
                term="neural network",
                definition="A computational model inspired by the structure and function of biological neural networks.",
                chapter_refs=["chapter_004"],
            ),
            Term(
                term_id="term_activation_function",
                book_id=self._book.book_id,
                term="activation function",
                definition="A function that determines the output of a neuron based on its weighted inputs.",
                chapter_refs=["chapter_004"],
            ),
            Term(
                term_id="term_backpropagation",
                book_id=self._book.book_id,
                term="backpropagation",
                definition="The primary algorithm for training neural networks by computing gradients and updating weights through the chain rule.",
                chapter_refs=["chapter_004"],
            ),
        ]

        for term in demo_terms:
            self._terms[term.term_id] = term
            self._term_index[term.term.lower()] = term.term_id

        # Update counts
        self._book.chapter_count = len(self._chapters)
        self._book.term_count = len(self._terms)

        return True


# Singleton instance
book_loader = BookLoader()


def get_book_loader() -> BookLoader:
    """Get the book loader instance."""
    return book_loader


# Initialize on import
book_loader.load_from_directory()
