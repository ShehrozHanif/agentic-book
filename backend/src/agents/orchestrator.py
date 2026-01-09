"""
Orchestrator Agent - Constitution VII (Single Authority)

The Orchestrator is the SOLE authority for agent invocation and flow coordination.
Per spec: "No agent may invoke another agent directly."

All agent execution flows through the Orchestrator.
"""

import logging
import time
from typing import Optional

from src.agents.base import AgentContext, AgentResponse, BaseAgent
from src.middleware.auth import AuthenticatedUser
from src.router.intent_router import intent_router
from src.router.intent_types import ContextType, IntentClassification, IntentType

logger = logging.getLogger(__name__)


class OrchestratorAgent(BaseAgent):
    """
    Central orchestrator for all agent coordination.

    Responsibilities:
    - Single entry point for all chatbot requests
    - Perform router-based intent classification BEFORE any response
    - Select the safest interpretation when intent is ambiguous
    - Invoke agents and skills ONLY through orchestration

    Authority Rule:
    - No agent may invoke another agent directly
    - All agent execution flows through the Orchestrator
    """

    def __init__(self):
        super().__init__("orchestrator")
        self._agents: dict[str, BaseAgent] = {}
        self._tutor_agent: Optional[BaseAgent] = None
        self._rag_agent: Optional[BaseAgent] = None
        self._auth_policy_agent: Optional[BaseAgent] = None

    def register_agent(self, agent: BaseAgent) -> None:
        """Register an agent with the orchestrator."""
        self._agents[agent.name] = agent
        logger.info(f"Registered agent: {agent.name}")

    def set_tutor_agent(self, agent: BaseAgent) -> None:
        """Set the tutor agent."""
        self._tutor_agent = agent
        self.register_agent(agent)

    def set_rag_agent(self, agent: BaseAgent) -> None:
        """Set the RAG agent."""
        self._rag_agent = agent
        self.register_agent(agent)

    def set_auth_policy_agent(self, agent: BaseAgent) -> None:
        """Set the auth/policy agent."""
        self._auth_policy_agent = agent
        self.register_agent(agent)

    async def handle_request(
        self,
        user: AuthenticatedUser,
        message: str,
        chapter_id: Optional[str] = None,
        chapter_title: Optional[str] = None,
        highlighted_text: Optional[str] = None,
        learning_depth: str = "beginner",
    ) -> AgentResponse:
        """
        Main entry point for all chatbot requests.

        This is the ONLY way to interact with agents.

        Args:
            user: Authenticated user
            message: User's message
            chapter_id: Current chapter context
            chapter_title: Chapter title for context
            highlighted_text: User's highlighted text (if any)
            learning_depth: User's learning preference

        Returns:
            AgentResponse with the result
        """
        start_time = time.time()

        # Step 1: Classify intent (BEFORE any response)
        intent = await intent_router.classify(
            message=message,
            chapter_id=chapter_id,
            chapter_title=chapter_title,
            highlighted_text=highlighted_text,
        )

        logger.info(
            f"Intent classified: {intent.intent_type.value} "
            f"(confidence: {intent.confidence:.2f}, context: {intent.context_type.value})"
        )

        # Step 2: Build agent context
        context = AgentContext(
            user_id=user.user_id,
            message=message,
            intent=intent,
            chapter_id=chapter_id,
            highlighted_text=highlighted_text,
            learning_depth=learning_depth,
        )

        # Step 3: Check for refusal conditions (policy takes precedence)
        if self._auth_policy_agent and intent.requires_refusal:
            response = await self._auth_policy_agent.process(context)
            response.processing_time_ms = (time.time() - start_time) * 1000
            return response

        # Step 4: Route to appropriate flow
        response = await self._route_to_flow(context, intent)

        # Add metadata
        response.intent_type = intent.intent_type.value
        response.context_type = intent.context_type.value
        response.confidence = intent.confidence
        response.processing_time_ms = (time.time() - start_time) * 1000

        return response

    async def _route_to_flow(
        self,
        context: AgentContext,
        intent: IntentClassification,
    ) -> AgentResponse:
        """
        Route to the appropriate agent flow based on intent.

        Per Constitution VII: Orchestrator selects and invokes agents.
        """
        intent_type = intent.intent_type

        # Handle refusal intents
        if intent_type in [
            IntentType.OUT_OF_SCOPE,
            IntentType.REFUSAL,
            IntentType.INSUFFICIENT_CONTEXT,
        ]:
            return await self._handle_refusal(context, intent_type)

        # Handle content intents
        if intent_type == IntentType.SUMMARY:
            return await self._handle_summary(context)
        elif intent_type == IntentType.DEFINITION:
            return await self._handle_definition(context)
        elif intent_type == IntentType.EXPLANATION:
            return await self._handle_explanation(context)
        elif intent_type == IntentType.QA:
            return await self._handle_qa(context)

        # Fallback
        return self._create_response(
            content="I'm not sure how to help with that. Please try rephrasing your question.",
            success=True,
        )

    async def _handle_refusal(
        self,
        context: AgentContext,
        intent_type: IntentType,
    ) -> AgentResponse:
        """Handle refusal intents."""
        if self._auth_policy_agent:
            return await self._auth_policy_agent.process(context)

        # Default refusal messages
        if intent_type == IntentType.OUT_OF_SCOPE:
            return self._create_refusal(
                reason="out_of_scope",
                message="I cannot answer this question as it is outside the scope of this textbook. "
                "I can only help with content from the book.",
            )
        elif intent_type == IntentType.INSUFFICIENT_CONTEXT:
            return self._create_refusal(
                reason="insufficient_context",
                message="The highlighted text is too brief to provide a meaningful answer. "
                "Please highlight a larger passage or ask a chapter-level question.",
            )
        else:
            return self._create_refusal(
                reason="policy",
                message="I'm unable to help with this request.",
            )

    async def _handle_summary(self, context: AgentContext) -> AgentResponse:
        """Handle summary requests."""
        if self._tutor_agent:
            return await self._tutor_agent.process(context)
        return self._create_response(
            content="Summary generation is not yet available.",
            success=False,
        )

    async def _handle_definition(self, context: AgentContext) -> AgentResponse:
        """Handle definition requests."""
        if self._tutor_agent:
            return await self._tutor_agent.process(context)
        return self._create_response(
            content="Term lookup is not yet available.",
            success=False,
        )

    async def _handle_explanation(self, context: AgentContext) -> AgentResponse:
        """
        Handle explanation requests.

        Per Constitution IX: Highlighted context takes precedence.
        """
        # For highlighted context, constrain strictly
        if context.intent.context_type == ContextType.HIGHLIGHTED:
            # RAG agent should NOT expand beyond highlighted text
            if self._tutor_agent:
                return await self._tutor_agent.process(context)

        # For chapter context, may use RAG
        if self._rag_agent and context.chapter_id:
            rag_response = await self._rag_agent.process(context)
            if rag_response.success and self._tutor_agent:
                # Use RAG content as additional context
                context.highlighted_text = (
                    context.highlighted_text or ""
                ) + f"\n\nRelevant book content:\n{rag_response.content}"
                return await self._tutor_agent.process(context)

        if self._tutor_agent:
            return await self._tutor_agent.process(context)

        return self._create_response(
            content="Explanation generation is not yet available.",
            success=False,
        )

    async def _handle_qa(self, context: AgentContext) -> AgentResponse:
        """Handle general Q&A requests."""
        # Similar to explanation but may be more general
        return await self._handle_explanation(context)

    async def process(self, context: AgentContext) -> AgentResponse:
        """
        Process method required by BaseAgent.

        For Orchestrator, use handle_request instead.
        """
        return self._create_response(
            content="Use handle_request for orchestrator interaction.",
            success=False,
        )

    def can_handle(self, context: AgentContext) -> bool:
        """Orchestrator can handle any context."""
        return True


# Singleton instance
orchestrator = OrchestratorAgent()


def get_orchestrator() -> OrchestratorAgent:
    """Get the orchestrator instance."""
    return orchestrator
