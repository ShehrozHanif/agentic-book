"""
Book Content Model - Constitution II

The single source of truth for all tutor responses.
Per spec: "Organized by chapters, containing text, terms, and concepts."
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class BookContent(BaseModel):
    """
    Represents the complete book.

    Per data-model.md: BookContent entity.
    Hackathon constraint: Single book, single edition.
    """

    book_id: str = Field(..., description="Unique identifier for the book")
    title: str = Field(..., description="Book title")
    edition: str = Field(..., description="Edition identifier")
    author: Optional[str] = None
    publication_year: Optional[int] = None

    # Content will be loaded separately
    chapter_count: int = 0
    term_count: int = 0

    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "book_id": "fundamentals-of-ml",
                "title": "Fundamentals of Machine Learning",
                "edition": "3rd Edition",
                "author": "Example Author",
                "publication_year": 2024,
                "chapter_count": 12,
                "term_count": 150,
            }
        }


class BookMetadata(BaseModel):
    """
    Lightweight book metadata for API responses.
    """

    book_id: str
    title: str
    edition: str
    chapter_count: int
    term_count: int

    @classmethod
    def from_book(cls, book: BookContent) -> "BookMetadata":
        """Create metadata from full book."""
        return cls(
            book_id=book.book_id,
            title=book.title,
            edition=book.edition,
            chapter_count=book.chapter_count,
            term_count=book.term_count,
        )
