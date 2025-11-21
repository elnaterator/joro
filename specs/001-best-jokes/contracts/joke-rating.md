# Contract: Joke Rating Extraction and Storage

**Feature**: Joro Best Jokes
**Interaction**: Converting user feedback to ratings and persisting them
**Date**: 2025-11-20

## Overview

This contract describes the interface between the agent's response generation (including sentiment interpretation) and the rating storage system. It defines how natural language feedback becomes a persistent numeric rating.

## Preconditions

- User has just received a joke from Joro
- User provides natural language feedback (e.g., "That's hilarious!", "Meh", "Not my style")
- Conversation is active and agent is processing the user's response

## Input

The agent receives:
- User feedback text (arbitrary natural language)
- Current agent state (including existing joke_ratings list)

**Example**:
```
User: "That's hilarious! I loved it!"
```

## Processing Steps

### Step 1: Agent Interprets Sentiment

The agent (Claude via Bedrock) processes the user feedback and extracts:
- Sentiment polarity (positive, neutral, negative)
- Intensity (strong, moderate, weak)
- Confidence in interpretation

### Step 2: Agent Generates Rating Statement

The agent includes in its response a clear rating statement that can be parsed:

**Valid patterns**:
- "I'd rate that feedback around 8/10"
- "That sounds like a 9/10 to me!"
- "I'm sensing about a 6/10 here"
- "Based on what you said, I'd say that's roughly a 2/10"

**Requirements**:
- Rating must be explicit integer 1-10
- Must appear as "X/10" in response
- Should be conversational (not just a number)

### Step 3: System Extracts Rating

Parser (regex) extracts:
```regex
(\d+)/10
```

This produces:
- Extracted rating (1-10)
- Source text snippet

### Step 4: System Calculates Confidence

Confidence score (0.0-1.0):
- **1.0**: Explicit rating stated by agent (e.g., "I'd rate that an 8/10")
- **0.7-0.9**: Implicit rating with qualifier (e.g., "sounds like a 7/10")
- **0.5-0.6**: Ambiguous feedback requiring interpretation
- **0.0-0.4**: Failed to extract or highly ambiguous

**Calculation**:
```python
if regex_match_found:
    confidence = 0.95  # Explicit
else:
    confidence = sentiment_confidence * 0.6  # Implicit with modifier
```

### Step 5: Create Rating Record

```python
rating_record = {
    "joke_text": last_joke_told,           # From previous context
    "category": last_joke_category,        # From previous context
    "rating": extracted_rating,            # 1-10
    "feedback_text": user_feedback,        # Full user text
    "timestamp_rated": iso_timestamp(),    # Current time
    "sentiment_confidence": confidence     # 0.0-1.0
}
```

### Step 6: Persist to State

- Append rating_record to state['joke_ratings']
- Recalculate state['average_rating']
- Call FileSessionManager.save_state()
- Confirm persistence

## Output

**Success Case**:
- Rating appended to state['joke_ratings']
- State persisted to ./sessions/{AGENT_ID}/{AGENT_ID}.json
- User receives acknowledgment (provided by agent's response)

**Example Agent Response**:
```
"Haha, I'm glad! I'd rate that reaction an 8/10—that kind of enthusiasm
tells me you really enjoyed it. I'll remember that tech jokes land well
with you!"
```

**Failure Case** (confidence < 0.4):
- Rating not recorded
- Agent asks for clarification: "I'm not quite sure how you felt about that.
  Did you like it?"
- Retry: Agent waits for more explicit feedback

## Validation Rules

| Rule | Value |
|------|-------|
| Rating must be integer | 1-10 inclusive |
| Rating must be extracted OR confidence > 0.3 | If confidence ≤ 0.3, ask for clarification |
| Confidence must be numeric | 0.0-1.0 |
| Timestamp must be valid | ISO 8601 format |
| Feedback text must be non-empty | Required |
| Joke text must exist | From previous message |

## Error Handling

### Scenario: Agent doesn't mention a rating

```
User: "ok"
Agent: "Got it! Quick question—did you enjoy that one?"
```

Action: Don't create rating; ask for clarification

### Scenario: Multiple ratings in one response

```
Agent: "I thought that was a solid 7/10... actually, 8/10 is better"
```

Action: Use last extracted rating (8/10)

### Scenario: Rating outside valid range

```
Agent: "I'd rate that 12/10!"
```

Action: Clamp to 10 or ask for clarification

## Success Criteria

- **SC-001**: 95%+ of user feedback results in a recorded rating
- **SC-005**: User receives visual confirmation ("I'd rate that...") in agent's response
- **SC-006**: Ratings inform future joke recommendations within 5-10 interactions

## Example Traces

### Trace 1: Positive Feedback

```
Joro: Why do programmers prefer dark mode? Because light attracts bugs!

User: That's hilarious!

Joro: [Processing sentiment: very positive, high confidence]
      I'm so glad! I'd rate that enthusiasm an 8/10—you really loved that one.
      It helps me learn your taste better.

[System extracts: rating=8, confidence=0.95]
[System creates and saves rating record]
[System updates state: average_rating increased, tech_joke in preferred_categories]
```

### Trace 2: Ambiguous Feedback

```
Joro: What do you call a fish wearing a bowtie? Sofishticated!

User: ok

Joro: [Processing sentiment: neutral, low confidence]
      I'm not quite sure how you felt about that one. Did you enjoy it,
      or would you prefer a different style?

[System does NOT extract rating; confidence too low]
[Waits for clarification from user]

User: Actually, that was pretty good!

Joro: [Processing: positive]
      Great! I'd rate that a 6/10 based on your response. Thanks for letting
      me know—those kinds of wordplay jokes are landing better now!

[System extracts: rating=6, confidence=0.85]
[System creates and saves rating record]
```

### Trace 3: Negative Feedback

```
Joro: Why did the scarecrow win an award? He was outstanding in his field!

User: That's terrible. I hate dad jokes.

Joro: [Processing: strong negative]
      Ha! Point taken—I'd rate that a 2/10 based on your reaction.
      I'll definitely steer clear of those dad-joke-style puns from now on.

[System extracts: rating=2, confidence=0.95]
[System creates and saves rating record]
[System updates state: disliked_categories includes "dad_joke"]
```
