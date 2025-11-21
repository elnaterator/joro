"""Integration tests for the full joke learning cycle.

Tests end-to-end learning flow: rating jokes, persisting data, and querying rankings.
"""


def test_full_learning_cycle():
    """Test complete learning cycle: add ratings, verify persistence, query results.

    This integration test simulates:
    1. User rates multiple jokes with different categories
    2. System calculates average and category preferences
    3. Agent can retrieve and display top/bottom jokes
    4. Data persists across multiple state iterations
    """
    from joro.agent.jokes import (
        add_joke_rating,
        get_top_jokes,
        get_bottom_jokes,
        get_startup_context,
        extract_rating_from_response,
    )

    # Arrange: Initial empty state
    state = {
        "joke_ratings": [],
        "average_rating": 0.0,
        "preferred_categories": [],
        "disliked_categories": [],
    }

    # Act: User rates multiple jokes (simulating feedback over time)
    # Scenario 1: High-rated tech joke
    state = add_joke_rating(
        state=state,
        joke_text="Why do programmers prefer dark mode? Because light attracts bugs!",
        category="tech",
        rating=9,
        feedback_text="That's hilarious!",
        sentiment_confidence=0.95,
    )

    # Scenario 2: Low-rated pun
    state = add_joke_rating(
        state=state,
        joke_text="I'm reading a book on the history of glue – can't put it down.",
        category="pun",
        rating=2,
        feedback_text="That's a terrible pun.",
        sentiment_confidence=0.9,
    )

    # Scenario 3: Medium-rated dad joke
    state = add_joke_rating(
        state=state,
        joke_text="What do you call a bear with no teeth? A gummy bear!",
        category="dad_joke",
        rating=5,
        feedback_text="It's okay I guess.",
        sentiment_confidence=0.7,
    )

    # Scenario 4: High-rated tech joke
    state = add_joke_rating(
        state=state,
        joke_text="How many programmers does it take to change a light bulb? None, that's a hardware problem!",
        category="tech",
        rating=8,
        feedback_text="Great one!",
        sentiment_confidence=0.92,
    )

    # Scenario 5: Low-rated dad joke
    state = add_joke_rating(
        state=state,
        joke_text="Why don't scientists trust atoms? Because they make up everything!",
        category="dad_joke",
        rating=3,
        feedback_text="Too cliché.",
        sentiment_confidence=0.85,
    )

    # Assert: Correct number of ratings stored
    assert len(state["joke_ratings"]) == 5, "All 5 ratings should be stored"

    # Assert: Average rating calculated correctly (9+2+5+8+3)/5 = 5.4
    expected_avg = (9 + 2 + 5 + 8 + 3) / 5
    assert abs(state["average_rating"] - expected_avg) < 0.01, f"Average should be {expected_avg}, got {state['average_rating']}"

    # Assert: Preferences identified correctly
    assert "tech" in state["preferred_categories"], "Tech should be preferred (avg > 7)"
    assert "pun" in state["disliked_categories"], "Pun should be disliked (avg < 4)"

    # Assert: get_top_jokes returns highest-rated jokes in order
    top_jokes = get_top_jokes(3, state["joke_ratings"])
    assert len(top_jokes) == 3, "Should return top 3"
    assert top_jokes[0]["rating"] == 9, "Highest rated should be first"
    assert top_jokes[1]["rating"] == 8, "Second highest should be second"
    assert top_jokes[2]["rating"] == 5, "Third should be 5"

    # Assert: get_bottom_jokes returns lowest-rated jokes in order
    bottom_jokes = get_bottom_jokes(2, state["joke_ratings"])
    assert len(bottom_jokes) == 2, "Should return bottom 2"
    assert bottom_jokes[0]["rating"] == 2, "Lowest should be first"
    assert bottom_jokes[1]["rating"] == 3, "Second lowest should be second"

    # Assert: Startup context includes top 20 jokes
    context = get_startup_context(state)
    assert isinstance(context, str), "Context should be a string"
    assert "previously rated jokes" in context.lower(), "Should mention previous jokes"
    # Should contain at least some of the top jokes
    assert "programmers prefer dark mode" in context, "Top joke should be in context"

    # Assert: Rating extraction from natural language responses works
    responses = [
        "I really enjoyed that, I'd rate that 9/10!",
        "Not great, more like a 2/10.",
        "Pretty decent, around 8/10.",
    ]
    for response in responses:
        rating, confidence = extract_rating_from_response(response)
        assert rating is not None, f"Should extract rating from: {response}"
        assert 1 <= rating <= 10, f"Rating should be 1-10, got {rating}"
        assert 0.0 <= confidence <= 1.0, f"Confidence should be 0.0-1.0, got {confidence}"

    # Assert: Full cycle persistence - all data available for next session
    assert len(state["joke_ratings"]) == 5
    assert state["average_rating"] > 0.0
    assert len(state["preferred_categories"]) > 0
    # Data would be persisted by FileSessionManager in real usage


def test_learning_cycle_with_no_initial_history():
    """Test learning cycle starting with empty state (new user).

    Ensures system handles new users gracefully:
    1. Empty startup context
    2. First rating stored correctly
    3. Preferences begin calculating
    """
    from joro.agent.jokes import add_joke_rating, get_startup_context, get_top_jokes

    # Arrange: Brand new user state
    state = {
        "joke_ratings": [],
        "average_rating": 0.0,
        "preferred_categories": [],
        "disliked_categories": [],
    }

    # Assert: Startup context for new user is helpful
    context = get_startup_context(state)
    assert "no previous jokes" in context.lower(), "Should mention no history for new users"

    # Act: First rating from new user
    state = add_joke_rating(
        state=state,
        joke_text="Why did the coffee file a police report? It got mugged!",
        category="pun",
        rating=7,
        feedback_text="Good one!",
        sentiment_confidence=0.85,
    )

    # Assert: Single rating stored and metrics update
    assert len(state["joke_ratings"]) == 1
    assert state["average_rating"] == 7.0
    # Not enough data for preferences yet (need category average > 7, not >= 7)
    assert len(state["preferred_categories"]) == 0  # One pun rated 7 is exactly at boundary, not preferred

    # Act: Add more ratings to establish preferences
    state = add_joke_rating(
        state=state,
        joke_text="Why did the scarecrow win an award? He was outstanding in his field!",
        category="pun",
        rating=8,
        feedback_text="Better!",
        sentiment_confidence=0.9,
    )

    # Assert: Preferences now clear (2 puns: 7 and 8 = avg 7.5 > 7)
    assert "pun" in state["preferred_categories"], "Pun should now be preferred"
    assert state["average_rating"] == 7.5

    # Assert: Top jokes function works with growing data
    top_jokes = get_top_jokes(2, state["joke_ratings"])
    assert len(top_jokes) == 2
    assert top_jokes[0]["rating"] == 8


def test_learning_cycle_category_preferences_evolution():
    """Test how category preferences evolve as more ratings accumulate.

    Verifies that preferred_categories and disliked_categories update correctly
    as new ratings shift category averages.
    """
    from joro.agent.jokes import add_joke_rating

    state = {
        "joke_ratings": [],
        "average_rating": 0.0,
        "preferred_categories": [],
        "disliked_categories": [],
    }

    # Step 1: Add initial tech jokes (good)
    state = add_joke_rating(
        state=state,
        joke_text="Joke 1",
        category="tech",
        rating=9,
        feedback_text="Great",
    )
    state = add_joke_rating(
        state=state,
        joke_text="Joke 2",
        category="tech",
        rating=8,
        feedback_text="Good",
    )
    # Tech average = 8.5 > 7, should be preferred
    assert "tech" in state["preferred_categories"]

    # Step 2: Add initial pun jokes (bad)
    state = add_joke_rating(
        state=state,
        joke_text="Joke 3",
        category="pun",
        rating=2,
        feedback_text="Bad",
    )
    state = add_joke_rating(
        state=state,
        joke_text="Joke 4",
        category="pun",
        rating=3,
        feedback_text="Worse",
    )
    # Pun average = 2.5 < 4, should be disliked
    assert "pun" in state["disliked_categories"]

    # Step 3: Improve pun rating to neutral
    state = add_joke_rating(
        state=state,
        joke_text="Joke 5",
        category="pun",
        rating=6,
        feedback_text="Not bad",
    )
    # Pun average = (2+3+6)/3 = 3.67, still < 4, remains disliked
    assert "pun" in state["disliked_categories"]

    # Step 4: Improve pun rating further
    state = add_joke_rating(
        state=state,
        joke_text="Joke 6",
        category="pun",
        rating=7,
        feedback_text="Better",
    )
    # Pun average = (2+3+6+7)/4 = 4.5, now between 4 and 7, neutral
    assert "pun" not in state["disliked_categories"]
    assert "pun" not in state["preferred_categories"]

    # Step 5: Make puns preferred
    state = add_joke_rating(
        state=state,
        joke_text="Joke 7",
        category="pun",
        rating=9,
        feedback_text="Excellent",
    )
    # Pun average = (2+3+6+7+9)/5 = 5.4, still neutral
    state = add_joke_rating(
        state=state,
        joke_text="Joke 8",
        category="pun",
        rating=10,
        feedback_text="Fantastic",
    )
    # Pun average = (2+3+6+7+9+10)/6 = 6.17, still neutral
    state = add_joke_rating(
        state=state,
        joke_text="Joke 9",
        category="pun",
        rating=9,
        feedback_text="Amazing",
    )
    # Pun average = (2+3+6+7+9+10+9)/7 = 6.57, still neutral
    state = add_joke_rating(
        state=state,
        joke_text="Joke 10",
        category="pun",
        rating=9,
        feedback_text="Love it",
    )
    # Pun average = (2+3+6+7+9+10+9+9)/8 = 6.875, still < 7
    # Add one more high rating to push over threshold
    state = add_joke_rating(
        state=state,
        joke_text="Joke 11",
        category="pun",
        rating=10,
        feedback_text="Best",
    )
    # Pun average = (2+3+6+7+9+10+9+9+10)/9 = 7.22 > 7
    assert "pun" in state["preferred_categories"], "Pun should now be preferred"
    assert "pun" not in state["disliked_categories"]

    # Tech should remain preferred throughout
    assert "tech" in state["preferred_categories"]
