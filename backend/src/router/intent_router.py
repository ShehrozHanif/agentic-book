"""
Intent Router - Constitution VIII

Gemini-based intent classification with fallback rules.
Per spec: Router classifies intent BEFORE any response generation.
Per T-C1a: Low-confidence fallback refuses rather than loops.
"""

import logging
from typing import Optional

import google.generativeai as genai

from src.router.config import router_config
from src.router.intent_types import (
    ContextType,
    IntentClassification,
    IntentType,
    get_intent_from_patterns,
)

logger = logging.getLogger(__name__)

# Classification prompt template
CLASSIFICATION_PROMPT = """You are an intent classifier for an AI textbook tutor.

The tutor helps users learn from a specific textbook. Your job is to classify the user's intent.

ALLOWED INTENTS:
- SUMMARY: User wants a summary of a chapter or section
- EXPLANATION: User wants an explanation of a concept (may have highlighted text)
- DEFINITION: User wants a term defined (e.g., "What is X?")
- QA: General question about book content
- OUT_OF_SCOPE: Question is not related to the textbook content
- INSUFFICIENT_CONTEXT: User has highlighted text but it's too brief to answer their question

CONTEXT:
- Book: {book_title}
- Current Chapter: {chapter_title}
- Has Highlighted Text: {has_highlighted}
{highlighted_context}

USER MESSAGE: {message}

Classify this intent. Respond with ONLY a JSON object:
{{
  "intent": "SUMMARY|EXPLANATION|DEFINITION|QA|OUT_OF_SCOPE|INSUFFICIENT_CONTEXT",
  "confidence": 0.0-1.0,
  "reasoning": "brief explanation"
}}
"""


class IntentRouter:
    """
    Router for classifying user intent using Gemini.

    Responsibilities:
    - Classify user messages into allowed intents
    - Determine context type (highlighted vs chapter)
    - Handle low-confidence cases per T-C1a
    """

    def __init__(self):
        self.config = router_config
        self._model = None

    def _get_model(self):
        """Get or initialize the Gemini model."""
        if self._model is None and self.config.api_key:
            genai.configure(api_key=self.config.api_key)
            self._model = genai.GenerativeModel(self.config.model_name)
        return self._model

    async def classify(
        self,
        message: str,
        chapter_id: Optional[str] = None,
        chapter_title: Optional[str] = None,
        highlighted_text: Optional[str] = None,
        book_title: str = "Fundamentals of Machine Learning",
    ) -> IntentClassification:
        """
        Classify user intent.

        Args:
            message: User's message
            chapter_id: Current chapter ID
            chapter_title: Current chapter title
            highlighted_text: User's highlighted/selected text (if any)
            book_title: Title of the book

        Returns:
            IntentClassification with intent type and confidence
        """
        # Determine context type
        context_type = self._determine_context_type(highlighted_text, chapter_id)

        # Check for insufficient highlighted context
        if context_type == ContextType.HIGHLIGHTED and highlighted_text:
            if len(highlighted_text.strip()) < 20:  # Very short selection
                return IntentClassification(
                    intent_type=IntentType.INSUFFICIENT_CONTEXT,
                    confidence=0.95,
                    context_type=context_type,
                    chapter_id=chapter_id,
                    reasoning="Highlighted text too brief for meaningful response",
                )

        # Try LLM classification first
        try:
            classification = await self._classify_with_llm(
                message=message,
                chapter_title=chapter_title or "Unknown",
                highlighted_text=highlighted_text,
                book_title=book_title,
            )

            # Handle low confidence per T-C1a
            if not classification.is_high_confidence:
                classification = self._handle_low_confidence(
                    message, classification, context_type
                )

            classification.context_type = context_type
            classification.chapter_id = chapter_id
            return classification

        except Exception as e:
            logger.warning(f"LLM classification failed: {e}")
            return self._fallback_classification(message, context_type, chapter_id)

    async def _classify_with_llm(
        self,
        message: str,
        chapter_title: str,
        highlighted_text: Optional[str],
        book_title: str,
    ) -> IntentClassification:
        """Classify using Gemini LLM."""
        model = self._get_model()
        if model is None:
            raise ValueError("Gemini API key not configured")

        # Build prompt
        highlighted_context = ""
        if highlighted_text:
            highlighted_context = f"\nHighlighted Text: {highlighted_text[:500]}..."

        prompt = CLASSIFICATION_PROMPT.format(
            book_title=book_title,
            chapter_title=chapter_title,
            has_highlighted="Yes" if highlighted_text else "No",
            highlighted_context=highlighted_context,
            message=message,
        )

        # Call Gemini
        response = model.generate_content(prompt)
        result_text = response.text.strip()

        # Parse JSON response
        import json

        # Extract JSON from response (handle markdown code blocks)
        if "```" in result_text:
            result_text = result_text.split("```")[1]
            if result_text.startswith("json"):
                result_text = result_text[4:]

        result = json.loads(result_text)

        return IntentClassification(
            intent_type=IntentType(result["intent"].lower()),
            confidence=float(result.get("confidence", 0.7)),
            context_type=ContextType.NONE,  # Will be set by caller
            reasoning=result.get("reasoning"),
        )

    def _determine_context_type(
        self,
        highlighted_text: Optional[str],
        chapter_id: Optional[str],
    ) -> ContextType:
        """
        Determine context type per Constitution IX.

        Precedence: Highlighted > Chapter > None
        """
        if highlighted_text and highlighted_text.strip():
            return ContextType.HIGHLIGHTED
        elif chapter_id:
            return ContextType.CHAPTER
        else:
            return ContextType.NONE

    def _handle_low_confidence(
        self,
        message: str,
        classification: IntentClassification,
        context_type: ContextType,
    ) -> IntentClassification:
        """
        Handle low-confidence classification per T-C1a.

        If ambiguity persists, system must refuse rather than loop.
        """
        behavior = self.config.low_confidence_behavior

        if behavior == "refuse":
            # Safest: refuse on ambiguity
            return IntentClassification(
                intent_type=IntentType.OUT_OF_SCOPE,
                confidence=0.5,
                context_type=context_type,
                reasoning="Low confidence classification - defaulting to refusal",
            )
        elif behavior == "default":
            # Use QA as default
            return IntentClassification(
                intent_type=IntentType.QA,
                confidence=classification.confidence,
                context_type=context_type,
                reasoning="Low confidence - using default QA intent",
            )
        else:
            # Return original classification
            return classification

    def _fallback_classification(
        self,
        message: str,
        context_type: ContextType,
        chapter_id: Optional[str],
    ) -> IntentClassification:
        """
        Pattern-based fallback when LLM is unavailable.
        """
        if not self.config.enable_pattern_fallback:
            # No fallback - refuse
            return IntentClassification(
                intent_type=IntentType.OUT_OF_SCOPE,
                confidence=0.5,
                context_type=context_type,
                chapter_id=chapter_id,
                reasoning="Router unavailable - refusing by default",
            )

        # Try pattern matching
        pattern_intent = get_intent_from_patterns(message)
        if pattern_intent:
            return IntentClassification(
                intent_type=pattern_intent,
                confidence=0.75,
                context_type=context_type,
                chapter_id=chapter_id,
                reasoning="Pattern-based classification (fallback)",
            )

        # Default to QA for in-context, OUT_OF_SCOPE otherwise
        if context_type != ContextType.NONE:
            return IntentClassification(
                intent_type=IntentType.QA,
                confidence=0.6,
                context_type=context_type,
                chapter_id=chapter_id,
                reasoning="Default QA intent (has context)",
            )
        else:
            return IntentClassification(
                intent_type=IntentType.OUT_OF_SCOPE,
                confidence=0.5,
                context_type=context_type,
                chapter_id=chapter_id,
                reasoning="No context and unknown intent - refusing",
            )


# Singleton instance
intent_router = IntentRouter()


def get_intent_router() -> IntentRouter:
    """Get the intent router instance."""
    return intent_router
