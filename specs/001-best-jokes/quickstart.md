# Development Quickstart: Joro Best Jokes

**Feature Branch**: `001-best-jokes`
**Date**: 2025-11-20

## Overview

This guide explains how to develop and test the Joro Best Jokes feature locally. The feature adds three capabilities: (1) automatic loading of top 20 jokes at startup, (2) sentiment-based rating conversion, and (3) top/bottom joke queries.

## Prerequisites

- Python 3.13+
- `uv` package manager
- AWS credentials configured (existing Bedrock access)
- Joro codebase checked out on `001-best-jokes` branch

## Quick Setup

```bash
# 1. Ensure dependencies are installed
uv sync

# 2. Activate virtual environment (optional)
source .venv/bin/activate

# 3. Verify AWS credentials
aws sts get-caller-identity

# 4. Run Joro in development
make dev
```

## Feature Development Steps

### Phase 1: Extend Agent State Schema

**File**: `src/joro/agent/factory.py`

In `create_joro_agent()`, extend the `initial_state` dict:

```python
initial_state = {
    # Existing fields
    "total_jokes_told": 0,
    "preferred_categories": [],
    "disliked_categories": [],
    "rating_history": [],
    "average_rating": 0.0,

    # NEW: Joke rating history
    "joke_ratings": []  # List of {joke_text, category, rating, feedback_text, ...}
}
```

### Phase 2: Create Jokes Module

**New File**: `src/joro/agent/jokes.py`

Core functions:

```python
def get_top_jokes(n: int, ratings: list[dict]) -> list[dict]:
    """Get top N jokes sorted by rating descending."""
    return sorted(ratings, key=lambda r: r['rating'], reverse=True)[:n]

def get_bottom_jokes(n: int, ratings: list[dict]) -> list[dict]:
    """Get bottom N jokes sorted by rating ascending."""
    return sorted(ratings, key=lambda r: r['rating'])[:n]

def add_joke_rating(state: dict, joke_text: str, category: str,
                    rating: int, feedback_text: str,
                    sentiment_confidence: float = 0.8) -> dict:
    """Add a joke rating to the state and return updated state."""
    from datetime import datetime, timezone

    rating_record = {
        "joke_text": joke_text,
        "category": category,
        "rating": rating,
        "feedback_text": feedback_text,
        "timestamp_rated": datetime.now(timezone.utc).isoformat(),
        "sentiment_confidence": sentiment_confidence
    }

    state['joke_ratings'].append(rating_record)
    _recalculate_averages(state)
    return state

def get_startup_context(state: dict) -> str:
    """Get top 20 jokes for startup context."""
    top_jokes = get_top_jokes(20, state.get('joke_ratings', []))
    if not top_jokes:
        return "No previous jokes rated yet."

    context = "Your previously rated jokes (highest rated first):\n"
    for i, joke in enumerate(top_jokes, 1):
        context += f"{i}. [{joke['rating']}/10] {joke['joke_text']}\n"
    return context
```

### Phase 3: Update System Prompt

**File**: `src/joro/config/prompts.py`

Update `JORO_SYSTEM_PROMPT` to include:

```
When the user provides feedback on a joke, extract the sentiment and rate it 1-10.
Express the rating clearly in your response, e.g., "I'd rate that an 8/10"
or "Sounds like that's about a 5/10 to me."

If the user asks to see their "top X jokes" or "bottom X jokes", retrieve and
display them ranked by rating with visible scores.
```

### Phase 4: Modify Factory to Load Top Jokes

**File**: `src/joro/agent/factory.py`

In `create_joro_agent()`, after creating the agent:

```python
from joro.agent.jokes import get_startup_context

# Load user preferences into system message
startup_joke_context = get_startup_context(initial_state)
system_prompt = f"{JORO_SYSTEM_PROMPT}\n\n{startup_joke_context}"
```

### Phase 5: Add CLI Commands

**File**: `src/joro/cli/interface.py`

In `JoroCLI._conversation_loop()`, add handlers for top/bottom queries:

```python
if "top" in user_input.lower():
    # Agent will recognize and handle
    pass  # Natural language handling via agent

if "bottom" in user_input.lower():
    # Agent will recognize and handle
    pass  # Natural language handling via agent
```

### Phase 6: Add Display Formatting

**File**: `src/joro/cli/formatting.py`

Add function to format joke lists:

```python
def print_joke_list(jokes: list[dict], list_type: str = "top") -> None:
    """Display a ranked list of jokes."""
    if not jokes:
        print("No jokes available.")
        return

    print(f"\n{'Your ' + list_type + ' Jokes:' if list_type else 'Jokes'}\n")
    for i, joke in enumerate(jokes, 1):
        print(f"{i}. \"{joke['joke_text']}\"")
        print(f"   ⭐ Rating: {joke['rating']}/10\n")
```

## Testing Locally

### Test 1: Sentiment Extraction

```bash
$ make dev
Joro: Tell me a joke!
Joro: Why do programmers prefer dark mode? Because light attracts bugs!
You: That's hilarious!

# Verify Claude extracts a rating, e.g.:
# "I'd rate that enthusiasm an 8/10..."
```

Expected: Rating 8-10 recorded.

### Test 2: Rating Persistence

```bash
$ make dev
You: I already rated some jokes. Show me my favorites.
# Should display saved jokes from previous session

# Restart and confirm data persists
$ make dev
You: What are my top jokes?
# Should show same jokes
```

Expected: Ratings persist across sessions.

### Test 3: Top/Bottom Queries

```bash
$ make dev
You: Show me my top 5 jokes
# Should display 5 highest-rated jokes

You: What are my bottom 3 jokes?
# Should display 3 lowest-rated jokes
```

Expected: Results ranked and limited correctly.

### Test 4: Edge Cases

```bash
# Test with new user (no ratings)
rm sessions/joro_v1/joro_v1.json
$ make dev
You: What are my top jokes?
# Should explain no jokes rated yet

# Test with N exceeding available jokes
You: Show me my top 50 jokes
# Should return all available, not error

# Test with invalid N
You: Show me my top -5 jokes
# Should ask for clarification or handle gracefully
```

## Running Unit Tests

```bash
# Run tests for joke rating logic
pytest tests/unit/test_joke_ratings.py -v

# Run tests for joke queries
pytest tests/unit/test_joke_queries.py -v

# Run integration test
pytest tests/integration/test_joke_learning.py -v
```

## Debugging

### Check Agent State

```python
# In interactive Python
from joro.agent.factory import create_joro_agent
agent = create_joro_agent()
state = agent.state
print(state.get('joke_ratings'))  # View all ratings
print(len(state.get('joke_ratings')))  # Count ratings
```

### Verify Rating Extraction

Add debug logging in `src/joro/agent/jokes.py`:

```python
import logging
logger = logging.getLogger(__name__)

def add_joke_rating(...):
    logger.debug(f"Adding rating: {rating_record}")
    # ... rest of function
```

### Check System Prompt

```python
from joro.config.prompts import JORO_SYSTEM_PROMPT
print(JORO_SYSTEM_PROMPT)
# Verify rating instructions are present
```

## Common Issues & Fixes

### Issue: Ratings not persisting

**Cause**: `FileSessionManager.save_state()` not called after rating

**Fix**: Ensure state is saved after `add_joke_rating()`:
```python
state = add_joke_rating(...)
session_manager.save_state(state)
```

### Issue: Top/bottom queries return empty

**Cause**: Agent doesn't recognize intent or ratings list is empty

**Fix**:
1. Verify system prompt mentions top/bottom handling
2. Verify `joke_ratings` is populated
3. Test with explicit feedback: "That's amazing! Rate it 9/10"

### Issue: Sentiment extraction too conservative

**Cause**: Agent refusing to assign ratings to ambiguous feedback

**Fix**: Update system prompt to be more assertive:
```
If you're not 100% sure, make your best guess and assign a rating anyway.
It's better to capture feedback than to skip it.
```

## Integration Checklist

- [ ] Agent state schema extended with `joke_ratings` field
- [ ] `jokes.py` module created with helper functions
- [ ] System prompt updated to include rating instructions
- [ ] Factory modified to load top 20 jokes on startup
- [ ] CLI interface recognizes top/bottom queries
- [ ] Formatting functions added for joke list display
- [ ] Rating extraction tested with various feedback
- [ ] Persistence verified across sessions
- [ ] Edge cases handled (no ratings, N > available, etc.)
- [ ] Tests written and passing
- [ ] Code reviewed for constitutional compliance
- [ ] Documentation (CLAUDE.md) updated

## Next Steps

After local testing:

1. Run `/speckit.tasks` to generate implementation tasks
2. Create feature branch commit
3. Submit for code review
4. Merge to main after approval

## Questions?

Refer to:
- `spec.md` for feature requirements
- `plan.md` for architecture decisions
- `data-model.md` for schema details
- `contracts/` for interaction contracts
