"""Configuration package for Joro the Jokester."""

from .settings import Config, config
from .prompts import JORO_SYSTEM_PROMPT

__all__ = ["Config", "config", "JORO_SYSTEM_PROMPT"]
