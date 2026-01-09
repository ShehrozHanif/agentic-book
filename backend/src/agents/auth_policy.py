"""
Auth & Policy Agent - Constitution V, XII

Enforces authentication, memory rules, refusals, and scope constraints.
Per spec: "Refusal overrides all tutor or retrieval outputs."
"""

import logging
from typing import Optional

from src.agents.base import AgentContext, AgentResponse, BaseAgent
from src.router.intent_types import IntentType

logger = logging.getLogger(__name__)


class AuthPolicyAgent(BaseAgent):
    """
    Agent for authentication and policy enforcement.

    Responsibilities:
    - Enforce authentication requirements
    - Handle refusals for out-of-scope requests
    - Enforce memory rules (user-scoped only)
    - Apply scope constraints

    Authority:
    - Refusal authority overrides all other agents
    - If this agent flags a response as invalid, system MUST refuse
    """

    def __init__(self):
        super().__init__("auth_policy")

    async def process(self, context: AgentContext) -> AgentResponse:
        """
        Process policy enforcement.

        Returns appropriate refusal or enforcement message.
        """
        intent_type = context.intent.intent_type

        # Handle different refusal types
        if intent_type == IntentType.OUT_OF_SCOPE:
            return self._handle_out_of_scope(context)
        elif intent_type == IntentType.INSUFFICIENT_CONTEXT:
            return self._handle_insufficient_context(context)
        elif intent_type == IntentType.REFUSAL:
            return self._handle_policy_refusal(context)
        else:
            # Not a refusal - should not reach here normally
            return self._create_response(
                content="Policy check passed.",
                success=True,
            )

    def can_handle(self, context: AgentContext) -> bool:
        """Check if this agent should handle the context."""
        return context.intent.requires_refusal

    def _handle_out_of_scope(self, context: AgentContext) -> AgentResponse:
        """
        Handle out-of-scope requests.

        Per Constitution II: RAG Agent retrieves only book content.
        Per Constitution XII: Refusal behavior always takes precedence.
        """
        message = self._build_out_of_scope_message(context.message)

        logger.info(f"Out-of-scope refusal for user {context.user_id}")

        return self._create_refusal(
            reason="out_of_scope",
            message=message,
        )

    def _handle_insufficient_context(self, context: AgentContext) -> AgentResponse:
        """
        Handle insufficient highlighted context.

        Per Constitution IX: If highlighted content is insufficient,
        system MUST explicitly state this and refuse to speculate.
        """
        highlighted_text = context.highlighted_text or ""
        text_preview = highlighted_text[:50] + "..." if len(highlighted_text) > 50 else highlighted_text

        message = f"""INSUFFICIENT CONTEXT

I cannot provide a complete explanation based on the highlighted text.

You have highlighted: "{text_preview}"

This selection does not contain sufficient context to answer your question.

When you highlight text, my responses are constrained strictly to that selection. I cannot expand beyond the highlighted content or speculate.

To get a more complete explanation, you may:

1. Highlight a larger passage that includes the full context
2. Clear your selection and ask a chapter-level question
3. Ask about specific terms without highlighting"""

        logger.info(f"Insufficient context refusal for user {context.user_id}")

        return self._create_refusal(
            reason="insufficient_context",
            message=message,
        )

    def _handle_policy_refusal(self, context: AgentContext) -> AgentResponse:
        """Handle general policy refusals."""
        message = """I'm unable to help with this request.

This tutor is designed to help you understand the content of your textbook. I can help you with:
- Questions about concepts covered in the book
- Explanations of highlighted passages
- Chapter summaries
- Definitions of terms used in the textbook

Please ask a question related to the book content."""

        return self._create_refusal(
            reason="policy",
            message=message,
        )

    def _build_out_of_scope_message(self, original_message: str) -> str:
        """Build a clear, non-suggestive out-of-scope refusal message."""
        return f"""OUTSIDE BOOK SCOPE

I cannot answer this question.

Your question appears to be outside the scope of this textbook. This tutor is designed to help you understand the content of "Fundamentals of Machine Learning" only.

I can help you with:
- Questions about concepts covered in the book
- Explanations of highlighted passages
- Chapter summaries
- Definitions of terms used in the textbook

Please ask a question related to the book content."""

    def validate_user_memory_access(
        self,
        requesting_user_id: str,
        target_user_id: str,
    ) -> bool:
        """
        Validate that memory access is user-scoped.

        Per Constitution XI: Memory is inaccessible across users.
        """
        return requesting_user_id == target_user_id

    def validate_content_source(self, source: str) -> bool:
        """
        Validate that content source is from the book.

        Per Constitution II: RAG Agent retrieves only book content.
        """
        allowed_sources = ["book", "chapter", "section", "term_index"]
        return source in allowed_sources


# Singleton instance
auth_policy_agent = AuthPolicyAgent()


def get_auth_policy_agent() -> AuthPolicyAgent:
    """Get the auth policy agent instance."""
    return auth_policy_agent
