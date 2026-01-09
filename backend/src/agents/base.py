"""
Base Agent - Abstract Foundation

Defines the contract for all agents in the system.
Per Constitution VII: Agents are isolated, reusable, and never autonomous beyond their mandate.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional

from src.router.intent_types import IntentClassification


@dataclass
class AgentContext:
    """
    Context passed to agents for processing.

    Contains all information needed for agent execution.
    """

    # User context
    user_id: str
    message: str

    # Intent classification (from router)
    intent: IntentClassification

    # Content context
    chapter_id: Optional[str] = None
    highlighted_text: Optional[str] = None

    # User preferences
    learning_depth: str = "beginner"
    language_preference: str = "en"

    # Execution metadata
    timestamp: datetime = field(default_factory=datetime.utcnow)
    request_id: Optional[str] = None


@dataclass
class AgentResponse:
    """
    Response from an agent.

    Structured output that can be processed by orchestrator.
    """

    # Response content
    content: str
    success: bool = True

    # Metadata
    agent_name: str = ""
    intent_type: str = ""
    context_type: str = ""
    confidence: float = 0.0

    # Refusal information (if applicable)
    is_refusal: bool = False
    refusal_reason: Optional[str] = None

    # Source references
    sources: list[str] = field(default_factory=list)

    # Processing metadata
    processing_time_ms: float = 0.0


class BaseAgent(ABC):
    """
    Abstract base class for all agents.

    All agents MUST:
    - Have a clear responsibility boundary
    - Not invoke other agents directly
    - Return structured AgentResponse
    - Be subordinate to the Orchestrator
    """

    def __init__(self, name: str):
        self.name = name
        self._is_invoked = False

    @abstractmethod
    async def process(self, context: AgentContext) -> AgentResponse:
        """
        Process a request within the agent's responsibility.

        Args:
            context: AgentContext with all necessary information

        Returns:
            AgentResponse with the result

        This method MUST:
        - Stay within the agent's defined responsibility
        - Not invoke other agents
        - Return a valid AgentResponse
        """
        pass

    @abstractmethod
    def can_handle(self, context: AgentContext) -> bool:
        """
        Check if this agent can handle the given context.

        Returns True if the agent is appropriate for this request.
        """
        pass

    def validate_context(self, context: AgentContext) -> bool:
        """
        Validate that the context has required fields.

        Override in subclasses for specific validation.
        """
        return context.user_id is not None and context.message is not None

    def _create_response(
        self,
        content: str,
        success: bool = True,
        is_refusal: bool = False,
        refusal_reason: Optional[str] = None,
        **kwargs: Any,
    ) -> AgentResponse:
        """Helper to create a properly structured response."""
        return AgentResponse(
            content=content,
            success=success,
            agent_name=self.name,
            is_refusal=is_refusal,
            refusal_reason=refusal_reason,
            **kwargs,
        )

    def _create_refusal(self, reason: str, message: str) -> AgentResponse:
        """Helper to create a refusal response."""
        return self._create_response(
            content=message,
            success=True,  # Refusal is a valid response
            is_refusal=True,
            refusal_reason=reason,
        )
