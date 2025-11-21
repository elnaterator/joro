"""Unit tests for joke query functions (top/bottom jokes).

Tests the core sorting and filtering logic for retrieving ranked joke lists.
"""

import pytest


def test_get_top_jokes_returns_sorted_descending():
    """Test that get_top_jokes returns jokes sorted by rating in descending order."""
    from joro.agent.jokes import get_top_jokes

    # Arrange: Create sample ratings in random order
    ratings = [
        {"joke_text": "Joke C", "rating": 5, "category": "pun"},
        {"joke_text": "Joke A", "rating": 9, "category": "tech"},
        {"joke_text": "Joke B", "rating": 7, "category": "dad_joke"},
    ]

    # Act: Get top 3 jokes
    result = get_top_jokes(3, ratings)

    # Assert: Should be sorted descending (9, 7, 5)
    assert len(result) == 3
    assert result[0]["rating"] == 9
    assert result[1]["rating"] == 7
    assert result[2]["rating"] == 5
    assert result[0]["joke_text"] == "Joke A"


def test_get_bottom_jokes_returns_sorted_ascending():
    """Test that get_bottom_jokes returns jokes sorted by rating in ascending order."""
    from joro.agent.jokes import get_bottom_jokes

    # Arrange: Create sample ratings in random order
    ratings = [
        {"joke_text": "Joke C", "rating": 5, "category": "pun"},
        {"joke_text": "Joke A", "rating": 2, "category": "tech"},
        {"joke_text": "Joke B", "rating": 8, "category": "dad_joke"},
    ]

    # Act: Get bottom 3 jokes
    result = get_bottom_jokes(3, ratings)

    # Assert: Should be sorted ascending (2, 5, 8)
    assert len(result) == 3
    assert result[0]["rating"] == 2
    assert result[1]["rating"] == 5
    assert result[2]["rating"] == 8
    assert result[0]["joke_text"] == "Joke A"


def test_get_top_jokes_limits_to_n():
    """Test that get_top_jokes returns at most N jokes."""
    from joro.agent.jokes import get_top_jokes

    # Arrange: Create 10 ratings
    ratings = [
        {"joke_text": f"Joke {i}", "rating": i, "category": "test"}
        for i in range(1, 11)
    ]

    # Act: Request top 5
    result = get_top_jokes(5, ratings)

    # Assert: Should return exactly 5, highest rated first
    assert len(result) == 5
    assert result[0]["rating"] == 10
    assert result[4]["rating"] == 6


def test_get_top_jokes_handles_n_exceeds_available():
    """Test that get_top_jokes handles N > available jokes gracefully."""
    from joro.agent.jokes import get_top_jokes

    # Arrange: Only 3 jokes available
    ratings = [
        {"joke_text": "Joke A", "rating": 3, "category": "test"},
        {"joke_text": "Joke B", "rating": 1, "category": "test"},
        {"joke_text": "Joke C", "rating": 2, "category": "test"},
    ]

    # Act: Request top 10 (more than available)
    result = get_top_jokes(10, ratings)

    # Assert: Should return all 3 jokes
    assert len(result) == 3
    assert result[0]["rating"] == 3


def test_get_bottom_jokes_handles_n_exceeds_available():
    """Test that get_bottom_jokes handles N > available jokes gracefully."""
    from joro.agent.jokes import get_bottom_jokes

    # Arrange: Only 3 jokes available
    ratings = [
        {"joke_text": "Joke A", "rating": 3, "category": "test"},
        {"joke_text": "Joke B", "rating": 1, "category": "test"},
        {"joke_text": "Joke C", "rating": 2, "category": "test"},
    ]

    # Act: Request bottom 10 (more than available)
    result = get_bottom_jokes(10, ratings)

    # Assert: Should return all 3 jokes, sorted ascending
    assert len(result) == 3
    assert result[0]["rating"] == 1
    assert result[2]["rating"] == 3


def test_get_top_jokes_empty_list():
    """Test that get_top_jokes handles empty ratings list."""
    from joro.agent.jokes import get_top_jokes

    # Arrange: Empty ratings
    ratings = []

    # Act: Request top 5
    result = get_top_jokes(5, ratings)

    # Assert: Should return empty list
    assert result == []


def test_get_bottom_jokes_empty_list():
    """Test that get_bottom_jokes handles empty ratings list."""
    from joro.agent.jokes import get_bottom_jokes

    # Arrange: Empty ratings
    ratings = []

    # Act: Request bottom 5
    result = get_bottom_jokes(5, ratings)

    # Assert: Should return empty list
    assert result == []


def test_get_top_jokes_single_joke():
    """Test that get_top_jokes works with a single joke."""
    from joro.agent.jokes import get_top_jokes

    # Arrange: Single rating
    ratings = [{"joke_text": "Only Joke", "rating": 7, "category": "test"}]

    # Act: Request top 1
    result = get_top_jokes(1, ratings)

    # Assert: Should return the single joke
    assert len(result) == 1
    assert result[0]["rating"] == 7


def test_get_bottom_jokes_single_joke():
    """Test that get_bottom_jokes works with a single joke."""
    from joro.agent.jokes import get_bottom_jokes

    # Arrange: Single rating
    ratings = [{"joke_text": "Only Joke", "rating": 3, "category": "test"}]

    # Act: Request bottom 1
    result = get_bottom_jokes(1, ratings)

    # Assert: Should return the single joke
    assert len(result) == 1
    assert result[0]["rating"] == 3


def test_get_top_jokes_preserves_all_fields():
    """Test that get_top_jokes preserves all joke fields."""
    from joro.agent.jokes import get_top_jokes

    # Arrange: Joke with multiple fields
    ratings = [
        {
            "joke_text": "Why did the programmer quit?",
            "category": "tech",
            "rating": 8,
            "feedback_text": "That's hilarious!",
            "timestamp_rated": "2025-11-20T12:00:00Z",
            "sentiment_confidence": 0.95,
        }
    ]

    # Act: Get top joke
    result = get_top_jokes(1, ratings)

    # Assert: All fields should be preserved
    assert result[0]["joke_text"] == "Why did the programmer quit?"
    assert result[0]["category"] == "tech"
    assert result[0]["rating"] == 8
    assert result[0]["feedback_text"] == "That's hilarious!"
    assert result[0]["timestamp_rated"] == "2025-11-20T12:00:00Z"
    assert result[0]["sentiment_confidence"] == 0.95


def test_get_bottom_jokes_preserves_all_fields():
    """Test that get_bottom_jokes preserves all joke fields."""
    from joro.agent.jokes import get_bottom_jokes

    # Arrange: Joke with multiple fields
    ratings = [
        {
            "joke_text": "Why did the joke fail?",
            "category": "dad_joke",
            "rating": 2,
            "feedback_text": "Not funny",
            "timestamp_rated": "2025-11-20T13:00:00Z",
            "sentiment_confidence": 0.8,
        }
    ]

    # Act: Get bottom joke
    result = get_bottom_jokes(1, ratings)

    # Assert: All fields should be preserved
    assert result[0]["joke_text"] == "Why did the joke fail?"
    assert result[0]["category"] == "dad_joke"
    assert result[0]["rating"] == 2
    assert result[0]["feedback_text"] == "Not funny"
    assert result[0]["timestamp_rated"] == "2025-11-20T13:00:00Z"
    assert result[0]["sentiment_confidence"] == 0.8
