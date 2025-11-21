# Contract: Top/Bottom Joke Queries

**Feature**: Joro Best Jokes
**Interaction**: User requests ranked list of best or worst jokes
**Date**: 2025-11-20

## Overview

This contract defines the interface for retrieving and displaying the user's top-rated and bottom-rated jokes. Users make natural language requests, the agent recognizes the intent, and helper functions retrieve and format the results.

## Preconditions

- User has accumulated at least one joke rating
- User asks a question in the form of "top N jokes" or "bottom N jokes"
- Agent state contains joke_ratings list with at least one entry

## Input

### User Request Examples

**Valid requests**:
- "Show me my top 5 jokes"
- "What are my bottom 3 jokes?"
- "Can you list my best 10 jokes?"
- "What jokes did I rate the lowest?"
- "My top jokes so far?"

### Agent Intent Recognition

The agent prompt is updated to recognize queries matching patterns:
```
(top|best|highest|favorite).{0,20}(\d+)
(bottom|worst|lowest|dislike).{0,20}(\d+)
```

Agent extracts:
- Intent: "top" or "bottom"
- N: positive integer (1-1000)

## Processing Steps

### Step 1: Agent Recognizes Query

Agent identifies intent and calls appropriate helper function:

```python
if "top" in user_message and number_found:
    get_top_jokes(n=number_found, ratings=state['joke_ratings'])
elif "bottom" in user_message and number_found:
    get_bottom_jokes(n=number_found, ratings=state['joke_ratings'])
```

### Step 2: Sort and Slice

**get_top_jokes(n, ratings)**:
1. Sort by rating descending: `sorted(ratings, key=lambda r: r['rating'], reverse=True)`
2. Take first N: `[:n]`
3. Return list of joke_rating dicts

**get_bottom_jokes(n, ratings)**:
1. Sort by rating ascending: `sorted(ratings, key=lambda r: r['rating'])`
2. Take first N: `[:n]`
3. Return list of joke_rating dicts

### Step 3: Format for Display

Convert list to human-readable format:

```
📊 Your Top 5 Jokes:

1. "Why do programmers prefer dark mode? Because light attracts bugs!"
   ⭐ Rating: 9/10

2. "What do you call a fish wearing a bowtie? Sofishticated!"
   ⭐ Rating: 8/10

3. "Why did the scarecrow win an award? He was outstanding in his field!"
   ⭐ Rating: 7/10

4. "How many programmers does it take to change a lightbulb? That's not a problem for DevOps!"
   ⭐ Rating: 7/10

5. "What's a programmer's favorite place to hang out? The Foo Bar!"
   ⭐ Rating: 6/10
```

### Step 4: Agent Presents Results

Agent provides context and results:

```
"Here are your top 5 jokes! Looking at these, I can see you really love
tech humor—all of these are programming or tech-related. I'll keep those
coming!"
```

## Output

**Success Case**:
- Formatted list displayed to user
- Results in descending order (top) or ascending order (bottom)
- Each joke includes rating clearly visible
- User receives commentary on patterns

**Edge Cases**:

### Case 1: N > Available Ratings

```
User: "Show me my top 50 jokes"
System: Only 15 jokes rated so far
Agent: "You've only rated 15 jokes so far! Here are all of them,
        sorted from best to worst:

        1. "Why do programmers..." ⭐ 9/10
        2. "What do you call..." ⭐ 8/10
        [... remaining 13 ...]"
```

### Case 2: No Ratings Available

```
User: "What are my top jokes?"
Agent: "We haven't rated any jokes yet! Tell me what you think of jokes
        as we go, and I'll keep track of your favorites."
```

### Case 3: N = 0 or Negative

```
User: "Show me my top 0 jokes"
Agent: "I'd be happy to show you your best jokes! What number would you
        like? Try 'top 5' or 'top 10'."
```

### Case 4: Ambiguous N

```
User: "Show me my top several jokes"
Agent: "Sure! How many would you like to see? Pick a number like 5, 10, or 20?"
```

## Validation Rules

| Rule | Behavior |
|------|----------|
| N must be positive integer | If N ≤ 0, ask user for clarification |
| N must be ≤ total ratings | Return all available if N exceeds |
| Ratings list must be non-empty | If empty, explain no data available |
| Sorting must be consistent | Top = descending, Bottom = ascending |
| Results must be in order | No shuffling or randomization |

## Error Handling

### Scenario: Ratings list is empty

```python
def get_top_jokes(n, ratings):
    if not ratings:
        return {
            "status": "no_data",
            "message": "No jokes rated yet",
            "count": 0
        }
```

**Agent response**:
```
"We haven't rated any jokes yet! As we chat, tell me what you think,
and I'll start tracking your favorites."
```

### Scenario: Parsing fails

```python
# If agent can't extract N from request
user_message = "Show me my top jokes"  # No number found
```

**Agent fallback**:
```
"I'd love to show you your best jokes! How many would you like—top 5? Top 10?"
```

### Scenario: Corrupted rating data

```python
# If rating['rating'] is invalid
if not (1 <= rating['rating'] <= 10):
    # Skip this rating
    continue
```

**Result**: Corrupted entries silently skipped; healthy entries displayed

## Performance Targets

- **Retrieval time**: <100ms to load all jokes (even 1000+)
- **Sorting time**: <200ms for 1000 jokes
- **Display time**: <100ms to format output
- **Total query time**: <500ms (well under SC-003 requirement of 1 second)

## Success Criteria Mapping

- **SC-003**: Users can retrieve top/bottom N jokes in under 1 second ✓ (500ms target)
- **SC-004**: Ranking is accurate—top N shows highest first ✓ (sorting enforced)
- **SC-005**: User receives visual feedback (numbered list + ratings) ✓ (formatting includes this)

## Example Traces

### Trace 1: Request Top Jokes

```
User: "What were my top 3 jokes?"

Agent: [Recognizes intent: top=3]
       [Calls get_top_jokes(3, state['joke_ratings'])]
       [Receives: 3 joke records sorted by rating descending]
       [Formats and presents:]

"Here are your top 3 jokes! You clearly loved these:

1. "Why do programmers prefer dark mode? Because light attracts bugs!"
   ⭐ Rating: 9/10

2. "What do you call a fish wearing a bowtie? Sofishticated!"
   ⭐ Rating: 8/10

3. "How many programmers does it take to change a lightbulb? None—that's a
   hardware problem!"
   ⭐ Rating: 8/10

All tech jokes! That's definitely your style."
```

### Trace 2: Request Bottom Jokes

```
User: "Show me my worst jokes"

Agent: [Recognizes intent: bottom=undefined, N=undefined]
       [Asks: "How many of your worst jokes would you like to see?"]

User: "Show me bottom 5"

Agent: [Recognizes intent: bottom=5]
       [Calls get_bottom_jokes(5, state['joke_ratings'])]
       [Receives: 5 joke records sorted by rating ascending]
       [Formats and presents:]

"Here are your bottom 5 jokes—the ones you rated lowest:

1. "Why did the scarecrow win an award? He was outstanding in his field!"
   ⭐ Rating: 2/10

2. "What do you call a boomerang that doesn't come back? A stick!"
   ⭐ Rating: 3/10

3. "What did the ocean say to the beach? Nothing, it just waved!"
   ⭐ Rating: 3/10

4. "Why don't scientists trust atoms? Because they make up everything!"
   ⭐ Rating: 4/10

5. "What's the best thing about Switzerland? I don't know, but their flag is
   a big plus!"
   ⭐ Rating: 4/10

I see—not a fan of dad jokes or puns! I'll focus on tech humor and wordplay instead."
```

### Trace 3: No Ratings Yet

```
User: "What are my top jokes?"

Agent: [Checks state['joke_ratings']]
       [List is empty]
       [Provides helpful message:]

"We haven't built up a collection of your favorites yet! As we chat and you
tell me what you think of jokes, I'll start keeping track. Once you've rated
a few, you can ask me anytime for your top ones!"
```

### Trace 4: Request Exceeds Available

```
User: "Show me my top 50 jokes"

Agent: [Recognizes intent: top=50]
       [Checks: state['joke_ratings'] has 12 entries]
       [Returns all 12, sorted by rating descending]
       [Presents:]

"You've rated 12 jokes so far! Here they are, from best to worst:

[displays all 12 sorted by rating descending]

Once you've rated more, you can ask for even bigger top lists!"
```
