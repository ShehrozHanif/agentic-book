"""
Chapter Model - Constitution II

A subdivision of the book containing text content.
"""

from typing import Optional

from pydantic import BaseModel, Field


class Section(BaseModel):
    """
    A subdivision of a chapter for finer-grained retrieval.

    Per data-model.md: Section entity.
    """

    section_id: str = Field(..., description="Unique identifier")
    chapter_id: str = Field(..., description="Parent chapter ID")
    title: Optional[str] = Field(None, description="Section heading")
    order: int = Field(..., description="Display order within chapter")
    content_text: str = Field(..., description="Section text content")
    page_range: Optional[str] = Field(None, description="e.g., '23-25'")

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "section_id": "ch4-s1",
                "chapter_id": "chapter_004",
                "title": "Introduction to Neural Networks",
                "order": 1,
                "content_text": "A neural network is a computational model...",
                "page_range": "101-105",
            }
        }


class Chapter(BaseModel):
    """
    A chapter of the book.

    Per data-model.md: Chapter entity.
    """

    chapter_id: str = Field(..., description="Unique identifier")
    book_id: str = Field(..., description="Parent book ID")
    title: str = Field(..., description="Chapter title")
    order: int = Field(..., description="Display order (1-indexed)")
    content_text: str = Field(..., description="Full chapter text")
    sections: list[Section] = Field(default_factory=list, description="Ordered sections")

    # Computed properties
    word_count: int = 0
    section_count: int = 0

    def __init__(self, **data):
        super().__init__(**data)
        self.word_count = len(self.content_text.split())
        self.section_count = len(self.sections)

    @property
    def content_preview(self) -> str:
        """First 200 characters of content."""
        return self.content_text[:200] if len(self.content_text) > 200 else self.content_text

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "chapter_id": "chapter_004",
                "book_id": "fundamentals-of-ml",
                "title": "Neural Network Architectures",
                "order": 4,
                "content_text": "This chapter introduces neural network architectures...",
                "sections": [],
            }
        }


class ChapterSummary(BaseModel):
    """
    Summary representation of a chapter for listings.
    """

    chapter_id: str
    title: str
    order: int
    content_preview: str
    word_count: int
    section_count: int

    @classmethod
    def from_chapter(cls, chapter: Chapter) -> "ChapterSummary":
        """Create summary from full chapter."""
        return cls(
            chapter_id=chapter.chapter_id,
            title=chapter.title,
            order=chapter.order,
            content_preview=chapter.content_preview,
            word_count=chapter.word_count,
            section_count=chapter.section_count,
        )
