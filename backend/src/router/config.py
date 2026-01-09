"""
Router Configuration

Configuration for intent routing and classification.
Includes confidence thresholds and model settings.
"""

from pydantic import BaseModel

from src.config import settings


class RouterConfig(BaseModel):
    """Configuration for the intent router."""

    # Model settings
    model_name: str = settings.router_model
    api_key: str = settings.gemini_api_key

    # Confidence threshold for classification
    # Per T-C1a: If below threshold, default to safest interpretation or refuse
    confidence_threshold: float = settings.router_confidence_threshold

    # Maximum retries for classification
    max_retries: int = 2

    # Timeout for router calls (seconds)
    timeout: float = 5.0

    # Enable fallback to pattern-based classification
    enable_pattern_fallback: bool = True

    # Low confidence behavior
    # "refuse" - Refuse on low confidence (safest)
    # "clarify" - Ask for clarification
    # "default" - Use default intent (QA)
    low_confidence_behavior: str = "refuse"


# Singleton configuration
router_config = RouterConfig()


def get_router_config() -> RouterConfig:
    """Get the router configuration instance."""
    return router_config
