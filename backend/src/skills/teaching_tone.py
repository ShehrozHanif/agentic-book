"""
Teaching Tone Skill - T-C5

Pedagogical consistency with semi-academic tone.
Per Constitution IV: Tutor Agent uses semi-academic style.
Per spec: "Advanced explanations must not exceed maximum depth present in the book."
"""

from enum import Enum
from typing import Optional

from src.skills.base import BaseSkill, SkillInput, SkillOutput


class LearningDepth(str, Enum):
    """Learning depth levels."""

    BEGINNER = "beginner"
    ADVANCED = "advanced"


# Tone guidelines for different depths
TONE_GUIDELINES = {
    LearningDepth.BEGINNER: {
        "style": "Clear, supportive, step-by-step",
        "vocabulary": "Simple terms, explain jargon when used",
        "structure": "Start with basics, build up gradually",
        "examples": "Use relatable analogies",
        "assumptions": "No prior knowledge assumed",
        "sentence_length": "Shorter sentences, one concept at a time",
    },
    LearningDepth.ADVANCED: {
        "style": "Concise, technical, efficient",
        "vocabulary": "Technical terms used directly",
        "structure": "Direct to key points",
        "examples": "Technical examples, edge cases",
        "assumptions": "Prior knowledge assumed",
        "sentence_length": "Can use longer, complex sentences",
    },
}


class TeachingToneSkill(BaseSkill):
    """
    Skill for maintaining pedagogical consistency.

    Responsibilities:
    - Apply appropriate tone for learning level
    - Ensure semi-academic style
    - Adapt depth without exceeding book content

    Trigger: Every response generation
    """

    def __init__(self):
        super().__init__("teaching_tone")

    def check_trigger(self, input: SkillInput) -> bool:
        """Always triggered for response generation."""
        return True

    def execute(self, input: SkillInput) -> SkillOutput:
        """
        Get tone guidelines for the current learning depth.
        """
        depth = self._parse_depth(input.learning_depth)
        guidelines = TONE_GUIDELINES[depth]

        return self._enforce(
            result={
                "depth": depth.value,
                "guidelines": guidelines,
                "instruction": self._build_tone_instruction(depth),
            },
            message=f"Tone guidelines for {depth.value} level",
        )

    def _parse_depth(self, depth_str: str) -> LearningDepth:
        """Parse learning depth string."""
        try:
            return LearningDepth(depth_str.lower())
        except ValueError:
            return LearningDepth.BEGINNER

    def _build_tone_instruction(self, depth: LearningDepth) -> str:
        """Build instruction for LLM response generation."""
        guidelines = TONE_GUIDELINES[depth]

        if depth == LearningDepth.BEGINNER:
            return f"""Respond in a clear, supportive teaching style appropriate for a beginner:

- Use simple, accessible language
- Explain any technical terms when first used
- Break down complex concepts step by step
- Use analogies to make concepts relatable
- Keep sentences concise and focused on one idea at a time
- Be encouraging and patient

Style: {guidelines['style']}
Remember: All explanations must come from the book content only."""

        else:  # ADVANCED
            return f"""Respond in a concise, technical style appropriate for an advanced learner:

- Use technical terminology directly (no need to define common terms)
- Be efficient - get to the key points quickly
- Include technical details and edge cases when relevant
- Assume familiarity with foundational concepts
- Can use longer, more complex sentences

Style: {guidelines['style']}
Remember: All explanations must come from the book content only. Do not exceed the depth present in the book."""

    def get_tone_instruction(self, learning_depth: str) -> str:
        """Get tone instruction for a given learning depth."""
        depth = self._parse_depth(learning_depth)
        return self._build_tone_instruction(depth)

    def validate_response_depth(
        self,
        response: str,
        learning_depth: str,
        book_max_depth: Optional[str] = None,
    ) -> tuple[bool, str]:
        """
        Validate that response doesn't exceed appropriate depth.

        Returns (is_valid, message).
        """
        depth = self._parse_depth(learning_depth)

        # Check for overly complex beginner responses
        if depth == LearningDepth.BEGINNER:
            # Simple heuristics for complexity
            avg_word_length = sum(len(w) for w in response.split()) / max(
                len(response.split()), 1
            )
            if avg_word_length > 8:
                return False, "Response may be too complex for beginner level"

        # For advanced, ensure we're not exceeding book depth
        if depth == LearningDepth.ADVANCED and book_max_depth:
            # This would need actual book depth metadata
            pass

        return True, "Response depth appropriate"


# Singleton instance
teaching_tone_skill = TeachingToneSkill()


def get_teaching_tone_skill() -> TeachingToneSkill:
    """Get the teaching tone skill instance."""
    return teaching_tone_skill
