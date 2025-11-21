# Data Model: Joro Best Jokes

**Feature**: Best Jokes Learning System
**Date**: 2025-11-20
**Status**: Phase 1 Design

## Entity: Joke Rating

Represents feedback on a joke with extracted sentiment-based rating.

### Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `joke_text` | string | Yes | The exact joke content that was told to the user |
| `category` | string | Yes | Joke category (e.g., "pun", "tech_joke", "dad_joke", "wordplay", "one-liner") |
| `rating` | integer (1-10) | Yes | Numeric rating extracted from user feedback |
| `feedback_text` | string | Yes | Original user feedback that generated this rating |
| `timestamp_rated` | ISO 8601 string | Yes | When the rating was recorded (e.g., "2025-11-20T15:32:00Z") |
| `sentiment_confidence` | float (0.0-1.0) | Yes | Confidence score of sentiment extraction (1.0 = explicit rating stated, 0.5 = ambiguous, 0.0 = failed) |

### Validation Rules

- `rating` must be between 1 and 10 inclusive
- `joke_text` must not be empty
- `category` must be one of predefined values or free-text category
- `timestamp_rated` must be valid ISO 8601 format
- `sentiment_confidence` must be between 0.0 and 1.0
- `feedback_text` must not be empty

### Example Record

```python
{
    "joke_text": "Why do programmers prefer dark mode? Because light attracts bugs!",
    "category": "tech_joke",
    "rating": 8,
    "feedback_text": "That's hilarious! I loved it!",
    "timestamp_rated": "2025-11-20T15:32:00Z",
    "sentiment_confidence": 0.95
}
```

---

## Entity: User Preferences State

Aggregate state for a user tracking all joke ratings and preferences.

### Core Structure

The agent state is extended with a new `joke_ratings` field. The complete state schema:

```python
{
    # Existing fields (unchanged)
    "total_jokes_told": int,
    "preferred_categories": list[str],      # Categories user likes most
    "disliked_categories": list[str],       # Categories user dislikes
    "rating_history": list[dict],           # DEPRECATED: will be replaced by joke_ratings
    "average_rating": float,                # Calculated from all ratings

    # NEW: Complete joke rating history
    "joke_ratings": [
        {
            "joke_text": str,
            "category": str,
            "rating": int,
            "feedback_text": str,
            "timestamp_rated": str,
            "sentiment_confidence": float
        },
        # ... more ratings in chronological order (oldest first)
    ]
}
```

### Derived Metrics

The following metrics are calculated from `joke_ratings`:

| Metric | Calculation | Purpose |
|--------|------------ |---------|
| `average_rating` | `mean(r['rating'] for r in joke_ratings)` | Overall satisfaction level |
| `preferred_categories` | Categories with avg rating > 7 | What to prioritize |
| `disliked_categories` | Categories with avg rating < 4 | What to avoid |
| `rating_count_by_category` | Count ratings per category | Distribution of feedback |
| `top_20` | `sorted(joke_ratings, key=rating, reverse=True)[:20]` | Priming context on startup |

### Relationships

- One **User Preferences State** per session (per `AGENT_ID`)
- Many **Joke Ratings** per User Preferences State
- Each **Joke Rating** references a unique instance (same joke told twice = two separate ratings)

---

## Storage & Persistence

### Location

File: `./sessions/{AGENT_ID}/{AGENT_ID}.json` (managed by `FileSessionManager`)

### Format

JSON representation of the complete agent state (as shown in Core Structure above).

### Initialization

**New User**: When a user starts Joro for the first time:
```python
state = {
    "total_jokes_told": 0,
    "preferred_categories": [],
    "disliked_categories": [],
    "rating_history": [],
    "average_rating": 0.0,
    "joke_ratings": []  # Empty list
}
```

**Returning User**: Loaded from persistent storage; all historical ratings present.

### Update Operations

1. **Adding a Rating**:
   - Append new rating dict to `joke_ratings` list
   - Recalculate `average_rating`
   - Update `preferred_categories` and `disliked_categories` based on new average
   - Call `FileSessionManager.save_state()` to persist

2. **Querying Top N Jokes**:
   - Load state from storage
   - Sort `joke_ratings` by `rating` descending
   - Take first N elements
   - Return without modifying state

3. **Querying Bottom N Jokes**:
   - Load state from storage
   - Sort `joke_ratings` by `rating` ascending
   - Take first N elements
   - Return without modifying state

---

## Data Constraints

### Capacity

- **Per session**: Up to 10,000 joke ratings (each ~500 bytes → ~5 MB JSON file)
- **Practical limit**: System targets <1 second query time; recommend archiving after 1,000+ ratings

### Performance Characteristics

- **Loading top 20 on startup**: O(n) scan to find max 20 ratings (~10ms for 1000 jokes)
- **Query top/bottom N**: O(n log n) sort + O(N) slice (~50ms for 1000 jokes, N=100)
- **Adding new rating**: O(1) append (~1ms)
- **All within success criteria**: SC-003 requires <1 second for queries

### Integrity

- No external schema validation; data integrity relies on:
  - Constructor/factory validation in `src/joro/agent/jokes.py`
  - System prompt prevents invalid feedback
  - Tests verify rating extraction logic

---

## Migration Notes

**From Phase 0 (current)**: The existing `rating_history` field (list of ratings by category) is deprecated. The new `joke_ratings` field is more detailed and enables top/bottom queries. Both fields coexist during transition to allow gradual migration.

**Backward Compatibility**: Code reads `joke_ratings` first; falls back to `rating_history` if empty. This allows old sessions to continue working while data structure evolves.
