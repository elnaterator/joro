"""Configuration settings for Joro the Jokester."""

import os
from typing import Final
from dotenv import load_dotenv

from .prompts import JORO_SYSTEM_PROMPT

# Load environment variables
load_dotenv()


class Config:
    """Application configuration with validation."""

    # AWS Settings
    AWS_REGION: Final[str] = os.getenv("AWS_REGION", "us-west-2")
    BEDROCK_MODEL_ID: Final[str] = os.getenv(
        "BEDROCK_MODEL_ID",
        "us.anthropic.claude-sonnet-4-v1:0"  # Cross-region inference profile
    )

    # Model Parameters
    TEMPERATURE: Final[float] = float(os.getenv("TEMPERATURE", "0.8"))
    MAX_TOKENS: Final[int] = int(os.getenv("MAX_TOKENS", "2000"))
    STREAMING: Final[bool] = os.getenv("STREAMING", "false").lower() == "true"

    # Conversation Settings
    MAX_CONVERSATION_MESSAGES: Final[int] = int(os.getenv("MAX_CONVERSATION_MESSAGES", "20"))

    # Session Management
    SESSION_DIRECTORY: Final[str] = os.getenv("SESSION_DIRECTORY", "./sessions")
    AGENT_ID: Final[str] = os.getenv("AGENT_ID", "joro_v1")

    # System Prompt
    SYSTEM_PROMPT: Final[str] = JORO_SYSTEM_PROMPT

    @classmethod
    def validate(cls) -> None:
        """Validate configuration values.

        Raises:
            ValueError: If configuration values are invalid
        """
        if not 0.0 <= cls.TEMPERATURE <= 1.0:
            raise ValueError(f"TEMPERATURE must be between 0.0 and 1.0, got {cls.TEMPERATURE}")

        if cls.MAX_TOKENS <= 0:
            raise ValueError(f"MAX_TOKENS must be positive, got {cls.MAX_TOKENS}")

        if cls.MAX_CONVERSATION_MESSAGES <= 0:
            raise ValueError(f"MAX_CONVERSATION_MESSAGES must be positive, got {cls.MAX_CONVERSATION_MESSAGES}")

        if not cls.AWS_REGION:
            raise ValueError("AWS_REGION cannot be empty")

        if not cls.BEDROCK_MODEL_ID:
            raise ValueError("BEDROCK_MODEL_ID cannot be empty")


# Global config instance
config = Config()
