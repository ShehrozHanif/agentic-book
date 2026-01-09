"""
Base Skill - Abstract Foundation

Skills encode deterministic behaviors that are advisory until triggered.
Per Constitution VIII: When triggered, skills are binding.
Skills are always subordinate to: (1) Constitution, (2) Specification, (3) Orchestrator
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class SkillInput:
    """Input for skill execution."""

    # Content to process
    content: str
    context: Optional[str] = None

    # User preferences
    learning_depth: str = "beginner"
    language_preference: str = "en"

    # Additional parameters
    params: dict[str, Any] = None

    def __post_init__(self):
        if self.params is None:
            self.params = {}


@dataclass
class SkillOutput:
    """Output from skill execution."""

    # Result
    result: Any
    success: bool = True

    # Metadata
    skill_name: str = ""
    triggered: bool = False
    message: Optional[str] = None

    # Enforcement action (if any)
    action: Optional[str] = None  # "enforce", "block", "modify", "pass"


class BaseSkill(ABC):
    """
    Abstract base class for all skills.

    Skills are:
    - Deterministic: Same input produces same output
    - Advisory: Until triggered by conditions
    - Binding: When triggered, enforcement is mandatory
    - Subordinate: Always below Constitution/Spec/Orchestrator

    Trigger conditions are defined by each skill.
    """

    def __init__(self, name: str):
        self.name = name
        self.is_triggered = False

    @abstractmethod
    def check_trigger(self, input: SkillInput) -> bool:
        """
        Check if this skill should be triggered.

        Returns True if the skill's trigger conditions are met.
        """
        pass

    @abstractmethod
    def execute(self, input: SkillInput) -> SkillOutput:
        """
        Execute the skill.

        This method is called when the skill is triggered.
        The result is binding and must be enforced.
        """
        pass

    def process(self, input: SkillInput) -> SkillOutput:
        """
        Main entry point for skill processing.

        Checks trigger conditions and executes if triggered.
        """
        self.is_triggered = self.check_trigger(input)

        if self.is_triggered:
            output = self.execute(input)
            output.skill_name = self.name
            output.triggered = True
            return output

        # Not triggered - pass through
        return SkillOutput(
            result=input.content,
            success=True,
            skill_name=self.name,
            triggered=False,
            action="pass",
        )

    def _create_output(
        self,
        result: Any,
        success: bool = True,
        action: str = "pass",
        message: Optional[str] = None,
    ) -> SkillOutput:
        """Helper to create skill output."""
        return SkillOutput(
            result=result,
            success=success,
            skill_name=self.name,
            triggered=self.is_triggered,
            action=action,
            message=message,
        )

    def _enforce(self, result: Any, message: str) -> SkillOutput:
        """Create an enforcement output."""
        return self._create_output(
            result=result,
            success=True,
            action="enforce",
            message=message,
        )

    def _block(self, message: str) -> SkillOutput:
        """Create a blocking output."""
        return self._create_output(
            result=None,
            success=False,
            action="block",
            message=message,
        )
