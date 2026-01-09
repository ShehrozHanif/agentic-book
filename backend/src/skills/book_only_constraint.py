"""
Book-Only Constraint Skill - T-C3

Prevents hallucination by enforcing book-only knowledge.
Per Constitution II: RAG Agent retrieves only book content.
Per spec: "External knowledge always blocked."
"""

import re
from typing import Optional

from src.skills.base import BaseSkill, SkillInput, SkillOutput


class BookOnlyConstraintSkill(BaseSkill):
    """
    Skill to enforce book-only content constraints.

    Responsibilities:
    - Detect external knowledge references
    - Block responses with non-book content
    - Validate content sources

    Trigger: Every response generation
    """

    def __init__(self):
        super().__init__("book_only_constraint")

        # Patterns that indicate external knowledge
        self.external_indicators = [
            r"according to (wikipedia|google|the internet)",
            r"as of (my|the) (knowledge|training)",
            r"i (don't|do not) have (access|information)",
            r"based on (my|general) knowledge",
            r"in (recent|current) (news|events)",
            r"as a (language|AI) model",
            r"i (can't|cannot) (browse|access) (the internet|external)",
            r"my training data",
        ]

        # Compile patterns
        self.patterns = [re.compile(p, re.IGNORECASE) for p in self.external_indicators]

    def check_trigger(self, input: SkillInput) -> bool:
        """Always triggered for response validation."""
        return True

    def execute(self, input: SkillInput) -> SkillOutput:
        """
        Validate content for book-only compliance.

        Checks for external knowledge indicators and blocks if found.
        """
        content = input.content

        # Check for external knowledge indicators
        violation = self._find_external_indicator(content)
        if violation:
            return self._block(
                f"Response contains external knowledge reference: '{violation}'. "
                "All content must come from the book only."
            )

        # Content passes book-only check
        return self._enforce(
            result=content,
            message="Content passes book-only constraint",
        )

    def _find_external_indicator(self, content: str) -> Optional[str]:
        """Find external knowledge indicator in content."""
        for pattern in self.patterns:
            match = pattern.search(content)
            if match:
                return match.group(0)
        return None

    def validate_source(self, source: str) -> bool:
        """
        Validate that a content source is from the book.

        Allowed sources: book content, chapters, sections, term index
        """
        allowed_sources = [
            "book",
            "chapter",
            "section",
            "term",
            "term_index",
            "highlighted_text",
        ]
        return source.lower() in allowed_sources

    def add_book_grounding_note(self, response: str, source: str) -> str:
        """Add a note indicating the response is book-grounded."""
        if source == "highlighted_text":
            return f"{response}\n\n_This explanation is based solely on the text you highlighted._"
        elif source in ["chapter", "section"]:
            return f"{response}\n\n_This information is derived from the textbook._"
        return response


# Singleton instance
book_only_constraint_skill = BookOnlyConstraintSkill()


def get_book_only_constraint_skill() -> BookOnlyConstraintSkill:
    """Get the book-only constraint skill instance."""
    return book_only_constraint_skill
