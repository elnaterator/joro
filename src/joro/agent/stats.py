"""Statistics tracking for Joro the Jokester."""

from typing import TypedDict
from strands import Agent


class AgentStats(TypedDict):
    """Agent statistics structure."""
    total_jokes_told: int
    average_rating: float
    preferred_categories: list[str]
    disliked_categories: list[str]
    total_ratings: int


def get_agent_stats(agent: Agent) -> AgentStats:
    """Get statistics about the agent's performance and learning.

    Args:
        agent: The Agent instance

    Returns:
        Dictionary with statistics about jokes told, ratings, and preferences
    """
    total_jokes = agent.state.get("total_jokes_told") or 0
    avg_rating = agent.state.get("average_rating") or 0.0
    preferred = agent.state.get("preferred_categories") or []
    disliked = agent.state.get("disliked_categories") or []
    joke_ratings = agent.state.get("joke_ratings") or []

    return AgentStats(
        total_jokes_told=total_jokes,
        average_rating=avg_rating,
        preferred_categories=preferred,
        disliked_categories=disliked,
        total_ratings=len(joke_ratings)
    )
