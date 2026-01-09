"""
Highlighted Context Skill - T-C2, Constitution IX

Enforces strict scope when highlighted text is present.
Per spec: "No expansion beyond highlighted text. Insufficient context detection works."
"""

from typing import Optional

from src.models.highlighted_text import is_context_sufficient
from src.skills.base import BaseSkill, SkillInput, SkillOutput


class HighlightedContextSkill(BaseSkill):
    """
    Skill for enforcing highlighted-context constraints.

    Responsibilities:
    - Enforce strict scope to highlighted text only
    - Detect insufficient context
    - Block chapter expansion when highlight is present

    Trigger: When highlighted text is provided

    Per Constitution IX:
    - Highlighted context ALWAYS takes precedence over chapter context
    - If insufficient to answer, system MUST explicitly state this
    - No speculation allowed
    """

    def __init__(self):
        super().__init__("highlighted_context")
        # Minimum context requirements
        self.min_characters = 10
        self.min_words = 2

    def check_trigger(self, input: SkillInput) -> bool:
        """Triggered when highlighted text is present."""
        highlighted_text = input.params.get("highlighted_text")
        return highlighted_text is not None and len(highlighted_text.strip()) > 0

    def execute(self, input: SkillInput) -> SkillOutput:
        """
        Enforce highlighted-context constraints.

        Steps:
        1. Validate context sufficiency
        2. Block chapter expansion
        3. Constrain response scope
        """
        highlighted_text = input.params.get("highlighted_text", "")
        question = input.content

        # Check context sufficiency
        is_sufficient, reason = is_context_sufficient(highlighted_text)

        if not is_sufficient:
            return self._create_insufficient_context_output(
                highlighted_text, reason, question
            )

        # Context is sufficient - enforce constraints
        return self._create_constrained_context_output(highlighted_text, question)

    def _create_insufficient_context_output(
        self,
        highlighted_text: str,
        reason: str,
        question: str,
    ) -> SkillOutput:
        """Create output for insufficient context."""
        preview = highlighted_text[:50] + "..." if len(highlighted_text) > 50 else highlighted_text

        return self._block(
            f"INSUFFICIENT_CONTEXT: {reason}. "
            f"Highlighted text: '{preview}'. "
            f"Question: '{question[:100]}'. "
            "Cannot expand beyond highlighted text per Constitution IX."
        )

    def _create_constrained_context_output(
        self,
        highlighted_text: str,
        question: str,
    ) -> SkillOutput:
        """Create output with enforced constraints."""
        return self._enforce(
            result={
                "highlighted_text": highlighted_text,
                "context_type": "highlighted",
                "constraints": {
                    "chapter_expansion_allowed": False,
                    "external_knowledge_allowed": False,
                    "speculation_allowed": False,
                },
                "instruction": self._build_constraint_instruction(highlighted_text),
            },
            message="Highlighted context constraints enforced",
        )

    def _build_constraint_instruction(self, highlighted_text: str) -> str:
        """Build instruction for LLM to enforce constraints."""
        return f"""CRITICAL CONSTRAINTS - You MUST follow these rules:

1. BASE YOUR RESPONSE ONLY ON THIS HIGHLIGHTED TEXT:
"{highlighted_text}"

2. DO NOT:
   - Add information not present in the highlighted text
   - Reference other parts of the book or chapter
   - Use external knowledge or general understanding
   - Speculate about what the text might mean
   - Assume context from surrounding content

3. IF THE HIGHLIGHTED TEXT IS INSUFFICIENT:
   - Clearly state what information is missing
   - Do not attempt to fill gaps with assumptions
   - Suggest the user highlight more context

4. YOUR RESPONSE MUST:
   - Only explain concepts present in the highlighted text
   - Use terminology from the highlighted text
   - Be constrained to what can be definitively stated from this selection

Remember: This explanation must be based SOLELY on the text highlighted above."""

    def validate_response(
        self,
        response: str,
        highlighted_text: str,
    ) -> tuple[bool, Optional[str]]:
        """
        Validate that a response stays within highlighted context bounds.

        Returns (is_valid, violation_reason).
        """
        # Simple validation - check for common violation patterns
        violation_patterns = [
            "in the chapter",
            "elsewhere in the book",
            "as mentioned earlier",
            "as we'll see later",
            "according to the previous section",
            "in general",
            "typically",
            "usually",
            "it's well known",
            "common knowledge",
        ]

        response_lower = response.lower()
        for pattern in violation_patterns:
            if pattern in response_lower:
                return False, f"Response may reference content outside highlighted text: '{pattern}'"

        return True, None

    def get_context_assessment(self, highlighted_text: str) -> dict:
        """
        Assess the highlighted text context.

        Returns assessment with sufficiency status and recommendations.
        """
        is_sufficient, reason = is_context_sufficient(highlighted_text)

        char_count = len(highlighted_text)
        word_count = len(highlighted_text.split())
        sentence_count = highlighted_text.count('.') + highlighted_text.count('!') + highlighted_text.count('?')

        return {
            "is_sufficient": is_sufficient,
            "reason": reason,
            "metrics": {
                "characters": char_count,
                "words": word_count,
                "sentences": max(sentence_count, 1),
            },
            "recommendations": self._get_recommendations(
                is_sufficient, char_count, word_count
            ),
        }

    def _get_recommendations(
        self,
        is_sufficient: bool,
        char_count: int,
        word_count: int,
    ) -> list[str]:
        """Get recommendations for improving context."""
        if is_sufficient:
            return []

        recommendations = []
        if char_count < 20:
            recommendations.append("Highlight a larger passage (at least 20 characters)")
        if word_count < 3:
            recommendations.append("Include more complete phrases or sentences")

        recommendations.append("Consider highlighting the full sentence or paragraph")
        recommendations.append("Or ask a chapter-level question without highlighting")

        return recommendations


# Singleton instance
highlighted_context_skill = HighlightedContextSkill()


def get_highlighted_context_skill() -> HighlightedContextSkill:
    """Get the highlighted context skill instance."""
    return highlighted_context_skill
