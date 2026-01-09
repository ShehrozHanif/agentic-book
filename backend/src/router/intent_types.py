"""
Intent Taxonomy - Constitution VIII

Defines the allowed intent classes for router-based classification.
Per spec: Router classifies intent BEFORE any response generation.
"""

from enum import Enum
from typing import Optional

from pydantic import BaseModel


class IntentType(str, Enum):
    """
    Allowed intent classes per task T-A2.

    Classification rules:
    - SUMMARY: Request for chapter/section summary
    - EXPLANATION: Request to explain a concept (highlighted or chapter-level)
    - DEFINITION: Request for term definition (sources from book, allows global lookup)
    - QA: General question about book content
    - OUT_OF_SCOPE: Question outside book content
    - REFUSAL: Request that must be refused (safety, policy)
    - INSUFFICIENT_CONTEXT: Highlighted text too limited to answer
    """

    SUMMARY = "summary"
    EXPLANATION = "explanation"
    DEFINITION = "definition"
    QA = "qa"
    OUT_OF_SCOPE = "out_of_scope"
    REFUSAL = "refusal"
    INSUFFICIENT_CONTEXT = "insufficient_context"


class ContextType(str, Enum):
    """
    Context type for the request.

    Per Constitution IX: Highlighted > Chapter > None
    """

    HIGHLIGHTED = "highlighted"
    CHAPTER = "chapter"
    NONE = "none"


class IntentClassification(BaseModel):
    """
    Router output for intent classification.

    Per data-model.md: IntentClassification entity.
    """

    intent_type: IntentType
    confidence: float  # 0.0 to 1.0
    context_type: ContextType
    chapter_id: Optional[str] = None
    reasoning: Optional[str] = None  # For debugging/logging

    @property
    def is_high_confidence(self) -> bool:
        """Check if classification meets confidence threshold."""
        from src.router.config import router_config

        return self.confidence >= router_config.confidence_threshold

    @property
    def requires_refusal(self) -> bool:
        """Check if intent requires refusal response."""
        return self.intent_type in [
            IntentType.OUT_OF_SCOPE,
            IntentType.REFUSAL,
            IntentType.INSUFFICIENT_CONTEXT,
        ]


# Intent detection patterns (for rule-based fallback)
INTENT_PATTERNS = {
    IntentType.SUMMARY: [
        "summarize",
        "summary",
        "sum up",
        "overview",
        "main points",
        "key takeaways",
    ],
    IntentType.DEFINITION: [
        "what is",
        "what are",
        "define",
        "definition",
        "meaning of",
        "what does",
    ],
    IntentType.EXPLANATION: [
        "explain",
        "how does",
        "why does",
        "what does this mean",
        "help me understand",
        "clarify",
    ],
}


def get_intent_from_patterns(message: str) -> Optional[IntentType]:
    """
    Simple pattern-based intent detection for fallback.

    Used when LLM router is unavailable or for quick classification.
    """
    message_lower = message.lower()

    for intent, patterns in INTENT_PATTERNS.items():
        for pattern in patterns:
            if pattern in message_lower:
                return intent

    return None
