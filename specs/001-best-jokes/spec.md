# Feature Specification: Joro Best Jokes

**Feature Branch**: `001-best-jokes`
**Created**: 2025-11-20
**Status**: Draft
**Input**: User description: "Joro best jokes. On startup joro should load the 20 best jokes for this user in order to learn the kind of jokes this user likes, so that joro can tell more similar jokes. Every time a user gives feedback on a joke, joro should convert this to a rating between 1 and 10 based on the sentiment of the feedback and save it. The user should be able to ask for the list of top N jokes or bottom N jokes where N is any number given by the user."

## User Scenarios & Testing

### User Story 1 - Load Best Jokes on Startup (Priority: P1)

When Joro starts a conversation with a returning user, it should automatically load and review the user's top 20 best-rated jokes from their history. This priming allows the agent to understand the user's joke preferences and inform its initial joke selection strategy, creating a personalized experience from the very first interaction.

**Why this priority**: This is the foundation of the learning system. Without historical context about user preferences, Joro cannot personalize its humor. This story enables the core value proposition of preference-based joke selection.

**Independent Test**: Can be fully tested by starting a returning user session and verifying that the agent receives the top 20 jokes in context before generating its first response.

**Acceptance Scenarios**:

1. **Given** a returning user with 50+ rated jokes in history, **When** the user starts Joro, **Then** the top 20 jokes (by rating) are loaded into the agent context automatically
2. **Given** a returning user with fewer than 20 rated jokes, **When** the user starts Joro, **Then** all available jokes are loaded (fewer than 20)
3. **Given** a new user with no joke history, **When** the user starts Joro, **Then** the system handles gracefully with no jokes loaded and proceeds normally

---

### User Story 2 - Convert Feedback to Ratings (Priority: P1)

Every time a user provides natural language feedback about a joke (e.g., "That was hilarious!", "Not my style", "Meh, okay I guess"), the system should intelligently interpret the sentiment and convert it to a numeric rating between 1 and 10. These ratings are automatically saved to the user's joke history, enabling continuous learning.

**Why this priority**: This is the mechanism that enables learning without requiring explicit rating actions. Converting natural feedback to ratings creates a low-friction learning loop that feels conversational while building the data needed for personalization.

**Independent Test**: Can be fully tested by providing various feedback statements and verifying that appropriate ratings (1-10) are extracted and saved to persistent storage.

**Acceptance Scenarios**:

1. **Given** a user provides positive feedback ("That's hilarious!"), **When** Joro processes the feedback, **Then** a rating of 8-10 is recorded
2. **Given** a user provides neutral feedback ("That's okay"), **When** Joro processes the feedback, **Then** a rating of 5-6 is recorded
3. **Given** a user provides negative feedback ("I didn't like that"), **When** Joro processes the feedback, **Then** a rating of 1-3 is recorded
4. **Given** a rating is created, **When** the session ends, **Then** the rating is persisted to the user's stored joke history

---

### User Story 3 - Query Top/Bottom Jokes (Priority: P2)

Users should be able to ask for a ranked list of their best or worst jokes using natural language commands like "show me my top 5 jokes" or "what are my bottom 10 jokes". The system should parse the user's request, retrieve the appropriate jokes from history, and display them in a ranked format.

**Why this priority**: This provides transparency into the learning system and allows users to explore their preferences. It's a P2 because it's valuable for user engagement but not critical for the core learning mechanism.

**Independent Test**: Can be fully tested by requesting top/bottom lists of various sizes and verifying the returned jokes are correctly ranked and limited to the requested count.

**Acceptance Scenarios**:

1. **Given** a user with 30+ rated jokes, **When** the user asks for "top 5 jokes", **Then** the 5 highest-rated jokes are displayed in descending order with their ratings
2. **Given** a user with 30+ rated jokes, **When** the user asks for "bottom 3 jokes", **Then** the 3 lowest-rated jokes are displayed in ascending order with their ratings
3. **Given** a user requests top N jokes where N exceeds available jokes, **When** the user requests this list, **Then** all available jokes are returned
4. **Given** a new user with no joke history, **When** the user asks for top/bottom jokes, **Then** a helpful message explains no jokes are available yet

---

### Edge Cases

- What happens when a user provides feedback that is ambiguous or neutral in sentiment (e.g., "ok")?
- How should the system handle feedback on the same joke multiple times (should it update the existing rating or create a new entry)?
- What if a user requests top 0 jokes or a negative number (N)?
- What if the sentiment analysis fails to produce a confident rating (e.g., mixed signals in feedback)?

## Requirements

### Functional Requirements

- **FR-001**: System MUST load the user's top 20 jokes (by rating) into the agent context at the start of each session
- **FR-002**: System MUST extract numeric ratings (1-10) from user feedback based on sentiment analysis of natural language
- **FR-003**: System MUST persist joke ratings to the user's session/storage after feedback is provided
- **FR-004**: System MUST store each rated joke with its text, rating score, and timestamp of rating
- **FR-005**: Users MUST be able to request top N jokes where N is any positive integer specified by the user
- **FR-006**: Users MUST be able to request bottom N jokes where N is any positive integer specified by the user
- **FR-007**: System MUST handle cases where requested N exceeds available jokes by returning all available jokes
- **FR-008**: System MUST present joke lists in ranked order (descending for top, ascending for bottom) with visible ratings
- **FR-009**: System MUST handle edge case where user has no rated jokes yet

### Key Entities

- **Joke**: Represents a specific joke told by Joro. Attributes: text (the joke content), category (e.g., pun, tech joke), timestamp_told (when it was told)
- **Joke Rating**: Represents user feedback on a joke. Attributes: joke_id (reference to the joke), rating (1-10 numeric score), feedback_text (original user feedback), timestamp_rated (when rating was given), sentiment_confidence (confidence score of sentiment extraction)
- **User Preferences State**: Aggregate tracking across all jokes. Attributes: total_jokes_told, total_jokes_rated, average_rating, preferred_categories, disliked_categories, rating_history (list of Joke Ratings)

## Success Criteria

### Measurable Outcomes

- **SC-001**: Users see personalized joke recommendations within the first 3 messages of conversation after the startup loading phase
- **SC-002**: System successfully converts at least 95% of user feedback statements into appropriate ratings (1-10 scale)
- **SC-003**: Users can retrieve top/bottom N jokes in under 1 second
- **SC-004**: Joke ranking is accurate—top N jokes list shows highest-rated jokes first, bottom N shows lowest-rated jokes first
- **SC-005**: User receives visual feedback that their feedback has been recorded and rated (e.g., "Got it! I'd rate that feedback around a 7/10")
- **SC-006**: Returning users notice improvement in joke preference alignment within 5-10 interactions

## Assumptions

- **Sentiment Analysis**: We assume the agent's natural language understanding (via Claude) is sufficient to extract sentiment and produce reliable ratings without a dedicated sentiment analysis service
- **Storage Integration**: We assume the existing `FileSessionManager` in agent state can be extended to store joke ratings alongside preference tracking
- **Feedback Frequency**: We assume users will provide natural feedback regularly (at least every 3-5 jokes on average) for effective learning
- **Top/Bottom Request Format**: We assume the agent can reliably parse user requests for top/bottom N jokes through conversational understanding
- **Rating Persistence**: We assume ratings persist across sessions via the existing session storage mechanism
