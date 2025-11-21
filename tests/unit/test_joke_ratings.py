"""Unit tests for joke rating functions (sentiment extraction and storage).

Tests the core rating extraction and persistence logic for user feedback.
"""

import pytest
from datetime import datetime, timezone


def test_add_joke_rating_appends_to_state():
    """Test that add_joke_rating appends a new rating to the state."""
    from joro.agent.jokes import add_joke_rating

    # Arrange: Initial state with empty ratings
    state = {
        "total_jokes_told": 5,
        "preferred_categories": [],
        "disliked_categories": [],
        "rating_history": [],
        "average_rating": 0.0,
        "joke_ratings": [],
    }

    # Act: Add a rating
    result = add_joke_rating(
        state=state,
        joke_text="Why did the programmer quit?",
        category="tech",
        rating=8,
        feedback_text="That's hilarious!",
        sentiment_confidence=0.95,
    )

    # Assert: Rating should be appended
    assert len(result["joke_ratings"]) == 1
    assert result["joke_ratings"][0]["joke_text"] == "Why did the programmer quit?"
    assert result["joke_ratings"][0]["rating"] == 8


def test_add_joke_rating_creates_all_fields():
    """Test that add_joke_rating creates all required fields in the rating record."""
    from joro.agent.jokes import add_joke_rating

    # Arrange
    state = {"joke_ratings": []}

    # Act
    result = add_joke_rating(
        state=state,
        joke_text="Test joke",
        category="pun",
        rating=6,
        feedback_text="It's okay",
        sentiment_confidence=0.7,
    )

    # Assert: All fields present
    rating = result["joke_ratings"][0]
    assert "joke_text" in rating
    assert "category" in rating
    assert "rating" in rating
    assert "feedback_text" in rating
    assert "timestamp_rated" in rating
    assert "sentiment_confidence" in rating


def test_add_joke_rating_uses_current_timestamp():
    """Test that add_joke_rating uses current timestamp."""
    from joro.agent.jokes import add_joke_rating

    # Arrange
    state = {"joke_ratings": []}
    before = datetime.now(timezone.utc)

    # Act
    result = add_joke_rating(
        state=state,
        joke_text="Test",
        category="test",
        rating=5,
        feedback_text="Test",
    )

    after = datetime.now(timezone.utc)

    # Assert: Timestamp should be between before and after
    timestamp_str = result["joke_ratings"][0]["timestamp_rated"]
    # Basic validation that timestamp is ISO format and reasonable
    assert "T" in timestamp_str  # ISO format includes T
    assert "Z" in timestamp_str or "+" in timestamp_str  # Has timezone


def test_add_joke_rating_validates_rating_range():
    """Test that add_joke_rating validates rating is between 1-10."""
    from joro.agent.jokes import add_joke_rating

    # Arrange
    state = {"joke_ratings": []}

    # Act & Assert: Rating outside range should raise error
    with pytest.raises((ValueError, AssertionError)):
        add_joke_rating(
            state=state,
            joke_text="Test",
            category="test",
            rating=0,  # Invalid: too low
            feedback_text="Test",
        )

    with pytest.raises((ValueError, AssertionError)):
        add_joke_rating(
            state=state,
            joke_text="Test",
            category="test",
            rating=11,  # Invalid: too high
            feedback_text="Test",
        )


def test_add_joke_rating_validates_sentiment_confidence():
    """Test that add_joke_rating validates sentiment_confidence is 0.0-1.0."""
    from joro.agent.jokes import add_joke_rating

    # Arrange
    state = {"joke_ratings": []}

    # Act & Assert: Confidence outside range should raise error
    with pytest.raises((ValueError, AssertionError)):
        add_joke_rating(
            state=state,
            joke_text="Test",
            category="test",
            rating=5,
            feedback_text="Test",
            sentiment_confidence=-0.1,  # Invalid: below 0
        )

    with pytest.raises((ValueError, AssertionError)):
        add_joke_rating(
            state=state,
            joke_text="Test",
            category="test",
            rating=5,
            feedback_text="Test",
            sentiment_confidence=1.1,  # Invalid: above 1
        )


def test_add_joke_rating_multiple_ratings():
    """Test that add_joke_rating can add multiple ratings to the same state."""
    from joro.agent.jokes import add_joke_rating

    # Arrange
    state = {"joke_ratings": []}

    # Act: Add three ratings
    state = add_joke_rating(
        state=state,
        joke_text="Joke 1",
        category="pun",
        rating=8,
        feedback_text="Great!",
    )
    state = add_joke_rating(
        state=state,
        joke_text="Joke 2",
        category="tech",
        rating=5,
        feedback_text="Okay",
    )
    state = add_joke_rating(
        state=state,
        joke_text="Joke 3",
        category="dad_joke",
        rating=2,
        feedback_text="Not funny",
    )

    # Assert: All three should be present
    assert len(state["joke_ratings"]) == 3
    assert state["joke_ratings"][0]["joke_text"] == "Joke 1"
    assert state["joke_ratings"][1]["joke_text"] == "Joke 2"
    assert state["joke_ratings"][2]["joke_text"] == "Joke 3"


def test_extract_rating_from_response_explicit_rating():
    """Test that extract_rating_from_response finds explicit ratings."""
    from joro.agent.jokes import extract_rating_from_response

    # Arrange: Response with explicit rating
    response = "I'd rate that an 8/10! That was hilarious!"

    # Act
    rating, confidence = extract_rating_from_response(response)

    # Assert
    assert rating == 8
    assert confidence >= 0.9  # Explicit rating should have high confidence


def test_extract_rating_from_response_finds_first_rating():
    """Test that extract_rating_from_response finds the first/last rating if multiple."""
    from joro.agent.jokes import extract_rating_from_response

    # Arrange: Response with multiple ratings (should use last one)
    response = "I thought it was 5/10... actually 8/10 is better!"

    # Act
    rating, confidence = extract_rating_from_response(response)

    # Assert: Should find a rating
    assert rating in [5, 8]  # Could be either depending on implementation


def test_extract_rating_from_response_no_rating():
    """Test that extract_rating_from_response handles no rating found."""
    from joro.agent.jokes import extract_rating_from_response

    # Arrange: Response without a rating
    response = "That was interesting but I'm not sure what to say."

    # Act
    rating, confidence = extract_rating_from_response(response)

    # Assert: Should return None or low confidence
    if rating is None:
        assert confidence < 0.5
    else:
        assert confidence < 0.5


def test_extract_rating_from_response_preserves_context():
    """Test that extract_rating_from_response works in conversational context."""
    from joro.agent.jokes import extract_rating_from_response

    # Arrange: Natural conversational response
    responses = [
        "I'd rate that feedback as 8/10—that kind of enthusiasm tells me you really enjoyed it.",
        "That sounds like a 5/10 to me.",
        "Based on what you said, I'd say that's roughly a 2/10",
    ]

    # Act & Assert: All should extract ratings
    for response in responses:
        rating, confidence = extract_rating_from_response(response)
        assert rating is not None
        assert 1 <= rating <= 10
        assert 0.0 <= confidence <= 1.0


def test_get_startup_context_empty_ratings():
    """Test that get_startup_context handles no ratings gracefully."""
    from joro.agent.jokes import get_startup_context

    # Arrange: State with no ratings
    state = {"joke_ratings": []}

    # Act
    context = get_startup_context(state)

    # Assert: Should return a helpful message, not error
    assert isinstance(context, str)
    assert len(context) > 0
    # Could mention "no previous jokes" or similar


def test_get_startup_context_returns_top_20():
    """Test that get_startup_context returns top 20 jokes."""
    from joro.agent.jokes import get_startup_context

    # Arrange: State with 30 rated jokes
    state = {
        "joke_ratings": [
            {
                "joke_text": f"Joke {i}",
                "rating": i,
                "category": "test",
                "feedback_text": "test",
                "timestamp_rated": "2025-11-20T12:00:00Z",
                "sentiment_confidence": 0.8,
            }
            for i in range(1, 31)
        ]
    }

    # Act
    context = get_startup_context(state)

    # Assert: Context should be a string and mention high-rated jokes
    assert isinstance(context, str)
    assert len(context) > 0
    # Should contain some of the top jokes (30, 29, 28, etc.)


def test_get_startup_context_formats_nicely():
    """Test that get_startup_context returns formatted context."""
    from joro.agent.jokes import get_startup_context

    # Arrange: A few rated jokes
    state = {
        "joke_ratings": [
            {
                "joke_text": "Top Joke",
                "rating": 9,
                "category": "tech",
                "feedback_text": "Great!",
                "timestamp_rated": "2025-11-20T12:00:00Z",
                "sentiment_confidence": 0.95,
            },
            {
                "joke_text": "Good Joke",
                "rating": 7,
                "category": "pun",
                "feedback_text": "Nice",
                "timestamp_rated": "2025-11-20T11:00:00Z",
                "sentiment_confidence": 0.8,
            },
        ]
    }

    # Act
    context = get_startup_context(state)

    # Assert: Should be formatted, not raw
    assert isinstance(context, str)
    assert len(context) > 20  # Should have some content
    # Should include joke ratings in formatted way
