"""Joke rating persistence and retrieval functions.

Handles storing joke ratings, extracting ratings from user feedback,
and retrieving top/bottom jokes for ranking displays.
"""

import re
from datetime import datetime, timezone
from typing import Optional


def get_top_jokes(n: int, ratings: list[dict]) -> list[dict]:
    """Get top N jokes sorted by rating in descending order.

    Args:
        n: Number of jokes to return
        ratings: List of joke rating dictionaries

    Returns:
        List of top N jokes sorted by rating (highest first)

    Example:
        >>> ratings = [
        ...     {"joke_text": "Joke A", "rating": 8},
        ...     {"joke_text": "Joke B", "rating": 5},
        ...     {"joke_text": "Joke C", "rating": 9},
        ... ]
        >>> top_jokes = get_top_jokes(2, ratings)
        >>> [j["rating"] for j in top_jokes]
        [9, 8]
    """
    if not ratings:
        return []

    sorted_ratings = sorted(ratings, key=lambda r: r["rating"], reverse=True)
    return sorted_ratings[:n]


def get_bottom_jokes(n: int, ratings: list[dict]) -> list[dict]:
    """Get bottom N jokes sorted by rating in ascending order.

    Args:
        n: Number of jokes to return
        ratings: List of joke rating dictionaries

    Returns:
        List of bottom N jokes sorted by rating (lowest first)

    Example:
        >>> ratings = [
        ...     {"joke_text": "Joke A", "rating": 8},
        ...     {"joke_text": "Joke B", "rating": 5},
        ...     {"joke_text": "Joke C", "rating": 2},
        ... ]
        >>> bottom_jokes = get_bottom_jokes(2, ratings)
        >>> [j["rating"] for j in bottom_jokes]
        [2, 5]
    """
    if not ratings:
        return []

    sorted_ratings = sorted(ratings, key=lambda r: r["rating"])
    return sorted_ratings[:n]


def extract_rating_from_response(response: str) -> tuple[Optional[int], float]:
    """Extract numeric rating from agent response using regex.

    Looks for patterns like "X/10" where X is 1-10.
    If multiple ratings found, uses the last one.

    Args:
        response: Agent's response text

    Returns:
        Tuple of (rating: int 1-10 or None, confidence: float 0.0-1.0)
        Confidence is 0.95+ if explicit "X/10" found,
        lower if ambiguous or no rating found

    Example:
        >>> extract_rating_from_response("I'd rate that an 8/10!")
        (8, 0.95)
        >>> extract_rating_from_response("Not sure")
        (None, 0.0)
    """
    # Look for explicit X/10 pattern
    matches = re.findall(r"(\d+)/10", response)

    if not matches:
        return None, 0.0

    # Use the last rating found in the response
    rating_str = matches[-1]
    rating = int(rating_str)

    # Validate rating is in valid range
    if rating < 1 or rating > 10:
        return None, 0.0

    # Explicit rating statement has high confidence
    confidence = 0.95

    return rating, confidence


def add_joke_rating(
    state: dict,
    joke_text: str,
    category: str,
    rating: int,
    feedback_text: str,
    sentiment_confidence: float = 0.8,
) -> dict:
    """Add a joke rating to the agent state.

    Creates a rating record with all required fields and appends to
    the state's joke_ratings list. Updates derived metrics.

    Args:
        state: Agent state dictionary
        joke_text: The joke text that was rated
        category: Joke category (e.g., "tech", "pun", "dad_joke")
        rating: Numeric rating 1-10
        feedback_text: Original user feedback text
        sentiment_confidence: Confidence of rating extraction (0.0-1.0)

    Returns:
        Updated state dictionary with new rating appended

    Raises:
        ValueError: If rating not 1-10 or confidence not 0.0-1.0

    Example:
        >>> state = {"joke_ratings": []}
        >>> updated = add_joke_rating(
        ...     state,
        ...     joke_text="Why did the programmer quit?",
        ...     category="tech",
        ...     rating=8,
        ...     feedback_text="That's hilarious!",
        ... )
        >>> len(updated["joke_ratings"])
        1
    """
    # Validate inputs
    if not (1 <= rating <= 10):
        raise ValueError(f"Rating must be 1-10, got {rating}")

    if not (0.0 <= sentiment_confidence <= 1.0):
        raise ValueError(
            f"sentiment_confidence must be 0.0-1.0, got {sentiment_confidence}"
        )

    # Create rating record
    rating_record = {
        "joke_text": joke_text,
        "category": category,
        "rating": rating,
        "feedback_text": feedback_text,
        "timestamp_rated": datetime.now(timezone.utc).isoformat(),
        "sentiment_confidence": sentiment_confidence,
    }

    # Append to state
    if "joke_ratings" not in state:
        state["joke_ratings"] = []

    state["joke_ratings"].append(rating_record)

    # Recalculate averages
    _recalculate_averages(state)

    return state


def _recalculate_averages(state: dict) -> None:
    """Recalculate average rating and category preferences.

    Updates state in-place:
    - average_rating: Mean of all ratings
    - preferred_categories: Categories with avg > 7
    - disliked_categories: Categories with avg < 4

    Args:
        state: Agent state dictionary
    """
    if not state.get("joke_ratings"):
        state["average_rating"] = 0.0
        state["preferred_categories"] = []
        state["disliked_categories"] = []
        return

    ratings_list = state["joke_ratings"]

    # Calculate overall average
    total = sum(r["rating"] for r in ratings_list)
    state["average_rating"] = total / len(ratings_list)

    # Calculate category averages
    category_ratings: dict[str, list[int]] = {}
    for rating_rec in ratings_list:
        category = rating_rec["category"]
        if category not in category_ratings:
            category_ratings[category] = []
        category_ratings[category].append(rating_rec["rating"])

    # Identify preferred and disliked categories
    preferred = []
    disliked = []

    for category, category_ratings_list in category_ratings.items():
        avg = sum(category_ratings_list) / len(category_ratings_list)
        if avg > 7:
            preferred.append(category)
        elif avg < 4:
            disliked.append(category)

    state["preferred_categories"] = preferred
    state["disliked_categories"] = disliked


def get_startup_context(state: dict) -> str:
    """Generate context for startup based on top 20 jokes.

    Formats the user's top 20 highest-rated jokes as context
    for the agent to reference when starting a new session.

    Args:
        state: Agent state dictionary

    Returns:
        Formatted string with top 20 jokes, or helpful message if none

    Example:
        >>> state = {
        ...     "joke_ratings": [
        ...         {"joke_text": "Top joke", "rating": 9, ...}
        ...     ]
        ... }
        >>> context = get_startup_context(state)
        >>> "Top joke" in context
        True
    """
    ratings = state.get("joke_ratings", [])

    if not ratings:
        return "No previous jokes rated yet."

    # Get top 20
    top_20 = get_top_jokes(20, ratings)

    if not top_20:
        return "No previous jokes rated yet."

    # Format as context
    context_lines = ["Your previously rated jokes (highest rated first):\n"]

    for i, joke_record in enumerate(top_20, 1):
        joke_text = joke_record["joke_text"]
        rating = joke_record["rating"]
        context_lines.append(f"{i}. [{rating}/10] {joke_text}")

    return "\n".join(context_lines)
