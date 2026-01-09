"""
Highlighted Text Model - Constitution IX

A user-selected passage from the book, used as Q&A context.
Per spec: "Highlighted context always takes precedence over chapter context."
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class HighlightedText(BaseModel):
    """
    Represents user-selected text from the book.

    Per data-model.md: HighlightedText entity.
    Session-scoped only (Constitution XI - no persistence).

    Context Precedence (Constitution IX):
    - When present, highlighted text takes precedence over chapter context
    - All responses constrained to this text only
    """

    selection_id: str = Field(..., description="Unique identifier (session-scoped)")
    user_id: str = Field(..., description="User who made the selection")
    chapter_id: str = Field(..., description="Source chapter")
    section_id: Optional[str] = Field(None, description="Source section (if applicable)")
    start_offset: int = Field(..., ge=0, description="Character offset start")
    end_offset: int = Field(..., gt=0, description="Character offset end")
    selected_text: str = Field(..., min_length=1, description="The highlighted content")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @field_validator("selected_text")
    @classmethod
    def validate_selected_text(cls, v: str) -> str:
        """Ensure selected text is not empty after stripping."""
        stripped = v.strip()
        if not stripped:
            raise ValueError("Selected text cannot be empty")
        return stripped

    @property
    def length(self) -> int:
        """Length of the selected text in characters."""
        return len(self.selected_text)

    @property
    def word_count(self) -> int:
        """Approximate word count of selected text."""
        return len(self.selected_text.split())

    @property
    def is_sufficient_context(self) -> bool:
        """
        Check if the highlighted text provides sufficient context.

        Minimum thresholds for meaningful responses:
        - At least 20 characters
        - At least 3 words
        """
        return self.length >= 20 and self.word_count >= 3

    @property
    def preview(self) -> str:
        """Short preview of the selected text (first 100 chars)."""
        if len(self.selected_text) <= 100:
            return self.selected_text
        return self.selected_text[:100] + "..."

    class Config:
        json_schema_extra = {
            "example": {
                "selection_id": "sel_abc123",
                "user_id": "usr_12345",
                "chapter_id": "chapter_004",
                "section_id": "ch4-s1",
                "start_offset": 156,
                "end_offset": 298,
                "selected_text": "The fundamental unit is the artificial neuron, which receives inputs, applies weights, and produces an output through an activation function.",
            }
        }


class HighlightedTextRequest(BaseModel):
    """
    Request model for highlighted text in chat API.

    Simplified version for API requests (no offsets required).
    """

    text: str = Field(..., min_length=1, description="The highlighted text content")
    chapter_id: Optional[str] = Field(None, description="Source chapter ID")
    section_id: Optional[str] = Field(None, description="Source section ID")

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: str) -> str:
        """Strip and validate text."""
        return v.strip()

    def to_highlighted_text(self, user_id: str, selection_id: str) -> HighlightedText:
        """Convert request to full HighlightedText model."""
        return HighlightedText(
            selection_id=selection_id,
            user_id=user_id,
            chapter_id=self.chapter_id or "unknown",
            section_id=self.section_id,
            start_offset=0,
            end_offset=len(self.text),
            selected_text=self.text,
        )


def is_context_sufficient(text: str) -> tuple[bool, str]:
    """
    Check if highlighted text is sufficient for a meaningful response.

    Returns (is_sufficient, reason).

    Per Constitution IX: If highlighted content is insufficient to answer,
    the system MUST explicitly state this and refuse to speculate.
    """
    if not text or not text.strip():
        return False, "No text highlighted"

    text = text.strip()
    char_count = len(text)
    word_count = len(text.split())

    # Minimum thresholds
    if char_count < 10:
        return False, "Highlighted text too short (less than 10 characters)"

    if word_count < 2:
        return False, "Highlighted text contains only one word"

    # Check for meaningful content (not just punctuation or whitespace)
    alpha_count = sum(1 for c in text if c.isalpha())
    if alpha_count < 5:
        return False, "Highlighted text contains insufficient alphabetic content"

    return True, "Context is sufficient"
