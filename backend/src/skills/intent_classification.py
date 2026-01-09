"""
Intent Classification Skill - T-C1

Deterministic intent classification guidance.
Per spec: "Runs before all agents. Confidence threshold defined."
"""

from src.router.intent_types import IntentClassification, IntentType, get_intent_from_patterns
from src.skills.base import BaseSkill, SkillInput, SkillOutput


class IntentClassificationSkill(BaseSkill):
    """
    Skill for intent classification assistance.

    Responsibilities:
    - Provide pattern-based intent hints
    - Validate intent classifications
    - Enforce confidence thresholds

    Trigger: Every request (assists router)
    """

    def __init__(self):
        super().__init__("intent_classification")
        self.confidence_threshold = 0.7

    def check_trigger(self, input: SkillInput) -> bool:
        """Always triggered - runs before all agents."""
        return True

    def execute(self, input: SkillInput) -> SkillOutput:
        """
        Provide intent classification guidance.

        Returns pattern-based intent hints for the router.
        """
        content = input.content

        # Get pattern-based intent
        pattern_intent = get_intent_from_patterns(content)

        # Check for obvious out-of-scope indicators
        out_of_scope_indicators = [
            "weather",
            "news",
            "stock",
            "sports",
            "politics",
            "celebrity",
            "recipe",
            "directions to",
            "how to cook",
            "what time",
        ]

        content_lower = content.lower()
        for indicator in out_of_scope_indicators:
            if indicator in content_lower:
                return self._enforce(
                    result={
                        "suggested_intent": IntentType.OUT_OF_SCOPE.value,
                        "confidence": 0.9,
                        "reason": f"Contains out-of-scope indicator: {indicator}",
                    },
                    message="Out-of-scope content detected",
                )

        # Return pattern-based suggestion
        if pattern_intent:
            return self._enforce(
                result={
                    "suggested_intent": pattern_intent.value,
                    "confidence": 0.75,
                    "reason": "Pattern match",
                },
                message=f"Pattern suggests {pattern_intent.value} intent",
            )

        # No strong signal
        return self._create_output(
            result={
                "suggested_intent": None,
                "confidence": 0.0,
                "reason": "No pattern match",
            },
            action="pass",
            message="No classification guidance",
        )

    def validate_classification(
        self,
        classification: IntentClassification,
    ) -> tuple[bool, str]:
        """
        Validate an intent classification.

        Returns (is_valid, reason).
        """
        # Check confidence threshold
        if classification.confidence < self.confidence_threshold:
            return False, f"Confidence {classification.confidence} below threshold {self.confidence_threshold}"

        # Validate intent type
        if classification.intent_type not in IntentType:
            return False, f"Invalid intent type: {classification.intent_type}"

        return True, "Classification valid"


# Singleton instance
intent_classification_skill = IntentClassificationSkill()


def get_intent_classification_skill() -> IntentClassificationSkill:
    """Get the intent classification skill instance."""
    return intent_classification_skill
