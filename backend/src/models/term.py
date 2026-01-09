"""
Term Model - Constitution II

An indexed term with its book-defined definition.
Per spec: "Definition must come from book content only."
"""

from typing import Optional

from pydantic import BaseModel, Field


class Term(BaseModel):
    """
    A term from the book's glossary/index.

    Per data-model.md: Term entity.
    Validation: Definition must come from book content only.
    No external definitions allowed (Constitution II).
    """

    term_id: str = Field(..., description="Unique identifier")
    book_id: str = Field(..., description="Parent book ID")
    term: str = Field(..., description="The term itself")
    definition: str = Field(..., description="Book's definition of the term")
    chapter_refs: list[str] = Field(
        default_factory=list, description="Chapters where term appears"
    )

    # Optional metadata
    page_refs: Optional[list[str]] = None
    related_terms: Optional[list[str]] = None
    category: Optional[str] = None

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "term_id": "term_neural_network",
                "book_id": "fundamentals-of-ml",
                "term": "neural network",
                "definition": "A computational model inspired by the structure and function of biological neural networks.",
                "chapter_refs": ["chapter_004", "chapter_005"],
                "page_refs": ["101", "125", "142"],
                "related_terms": ["artificial neuron", "activation function"],
                "category": "core_concepts",
            }
        }


class TermDefinition(BaseModel):
    """
    Term definition response for API.

    Per api-contracts.yaml: TermDefinition schema.
    """

    term: str
    definition: str
    chapter_refs: list[str] = Field(default_factory=list)

    @classmethod
    def from_term(cls, term_obj: Term) -> "TermDefinition":
        """Create definition response from Term."""
        return cls(
            term=term_obj.term,
            definition=term_obj.definition,
            chapter_refs=term_obj.chapter_refs,
        )


class TermNotFound(BaseModel):
    """
    Response when term is not found in book.

    Per FR-007: System MUST state term is not defined in book.
    """

    term: str
    message: str = "This term is not defined in the book."
    suggestion: Optional[str] = None
