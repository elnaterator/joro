"""Joro the Jokester - An AI comedian powered by AWS Bedrock."""

__version__ = "0.1.0"

from .cli import main
from .agent import create_joro_agent, get_agent_stats
from .config import config

__all__ = ["main", "create_joro_agent", "get_agent_stats", "config"]
