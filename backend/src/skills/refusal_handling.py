"""
Refusal Handling Skill - T-C4

Safe failure behavior with clear, non-suggestive refusals.
Per Constitution XII: Refusal behavior always takes precedence over helpfulness.
"""

from enum import Enum
from typing import Optional

from src.skills.base import BaseSkill, SkillInput, SkillOutput


class RefusalReason(str, Enum):
    """Reasons for refusal."""

    OUT_OF_SCOPE = "out_of_scope"
    INSUFFICIENT_CONTEXT = "insufficient_context"
    AUTHENTICATION_REQUIRED = "authentication_required"
    POLICY_VIOLATION = "policy_violation"
    AMBIGUOUS_INTENT = "ambiguous_intent"
    EXTERNAL_KNOWLEDGE_REQUIRED = "external_knowledge_required"


# Refusal message templates - Clear, brief, non-suggestive
REFUSAL_TEMPLATES = {
    RefusalReason.OUT_OF_SCOPE: """OUTSIDE BOOK SCOPE

I cannot answer this question.

This question is outside the scope of this textbook. This tutor is designed to help you understand the content of "{book_title}" only.

I can help you with:
- Questions about concepts covered in the book
- Explanations of highlighted passages
- Chapter summaries
- Definitions of terms used in the textbook

Please ask a question related to the book content.""",

    RefusalReason.INSUFFICIENT_CONTEXT: """INSUFFICIENT CONTEXT

I cannot provide a complete explanation based on the highlighted text.

You have highlighted: "{highlighted_preview}"

This selection does not contain sufficient context to answer your question.

When you highlight text, my responses are constrained strictly to that selection. I cannot expand beyond the highlighted content or speculate.

To get a more complete explanation, you may:
1. Highlight a larger passage that includes the full context
2. Clear your selection and ask a chapter-level question
3. Ask about specific terms without highlighting""",

    RefusalReason.AUTHENTICATION_REQUIRED: """AUTHENTICATION REQUIRED

You must sign in to access the tutor chatbot.

Chatbot features require authentication to:
- Ask questions about the book
- Request chapter summaries
- Get term definitions
- Save your learning preferences

You may continue reading the book without signing in.""",

    RefusalReason.POLICY_VIOLATION: """UNABLE TO ASSIST

I'm unable to help with this request.

This tutor is designed to help you understand textbook content through educational explanations. Please rephrase your question to focus on learning from the book.""",

    RefusalReason.AMBIGUOUS_INTENT: """CLARIFICATION NEEDED

I'm not sure what you're asking about.

Could you please rephrase your question? You can:
- Ask about a specific concept from the book
- Highlight text and ask "What does this mean?"
- Request a chapter summary
- Ask for a term definition""",

    RefusalReason.EXTERNAL_KNOWLEDGE_REQUIRED: """OUTSIDE BOOK CONTENT

I cannot answer this question using only the book content.

This question requires information that is not covered in the textbook. I can only provide answers based on the content of "{book_title}".

Please ask a question that can be answered from the book.""",
}


class RefusalHandlingSkill(BaseSkill):
    """
    Skill for generating safe, clear refusal messages.

    Responsibilities:
    - Generate appropriate refusal messages
    - Ensure refusals are clear and non-suggestive
    - Do not suggest external resources

    Trigger: When refusal is required
    """

    def __init__(self):
        super().__init__("refusal_handling")
        self.book_title = "Fundamentals of Machine Learning"

    def check_trigger(self, input: SkillInput) -> bool:
        """Check if refusal handling is needed."""
        reason = input.params.get("refusal_reason")
        return reason is not None

    def execute(self, input: SkillInput) -> SkillOutput:
        """Generate appropriate refusal message."""
        reason = input.params.get("refusal_reason")
        highlighted_text = input.params.get("highlighted_text", "")

        # Get reason enum
        try:
            refusal_reason = RefusalReason(reason)
        except ValueError:
            refusal_reason = RefusalReason.POLICY_VIOLATION

        # Generate message
        message = self.generate_refusal_message(
            reason=refusal_reason,
            highlighted_text=highlighted_text,
        )

        return self._enforce(
            result=message,
            message=f"Refusal generated: {refusal_reason.value}",
        )

    def generate_refusal_message(
        self,
        reason: RefusalReason,
        highlighted_text: Optional[str] = None,
        book_title: Optional[str] = None,
    ) -> str:
        """
        Generate a clear, non-suggestive refusal message.

        Per spec: "Clear, brief, non-suggestive refusals."
        """
        template = REFUSAL_TEMPLATES.get(reason, REFUSAL_TEMPLATES[RefusalReason.POLICY_VIOLATION])

        # Format template
        highlighted_preview = ""
        if highlighted_text:
            highlighted_preview = (
                highlighted_text[:50] + "..."
                if len(highlighted_text) > 50
                else highlighted_text
            )

        message = template.format(
            book_title=book_title or self.book_title,
            highlighted_preview=highlighted_preview,
        )

        return message

    def is_refusal_required(
        self,
        intent_type: str,
        confidence: float,
        has_context: bool,
    ) -> tuple[bool, Optional[RefusalReason]]:
        """
        Determine if a refusal is required.

        Returns (should_refuse, reason).
        """
        # Out of scope
        if intent_type == "out_of_scope":
            return True, RefusalReason.OUT_OF_SCOPE

        # Insufficient context
        if intent_type == "insufficient_context":
            return True, RefusalReason.INSUFFICIENT_CONTEXT

        # Low confidence with no context
        if confidence < 0.5 and not has_context:
            return True, RefusalReason.AMBIGUOUS_INTENT

        # Policy refusal
        if intent_type == "refusal":
            return True, RefusalReason.POLICY_VIOLATION

        return False, None


# Singleton instance
refusal_handling_skill = RefusalHandlingSkill()


def get_refusal_handling_skill() -> RefusalHandlingSkill:
    """Get the refusal handling skill instance."""
    return refusal_handling_skill
