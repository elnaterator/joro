---
description: "Task list for Joro Best Jokes feature implementation"
---

# Tasks: Joro Best Jokes

**Feature Branch**: `001-best-jokes`
**Input**: Design documents from `/specs/001-best-jokes/`
**Prerequisites**: plan.md (completed), spec.md (completed), data-model.md (completed)

**Overview**: This feature adds persistent joke rating history and preference-based joke selection. Three user stories are prioritized: (1) Load best jokes on startup (P1), (2) Convert feedback to ratings (P1), (3) Query top/bottom jokes (P2).

---

## Implementation Strategy

**MVP Scope**: User Stories 1 & 2 (both P1)
- Addresses core learning capability: storing ratings and priming agent context
- Independently testable and deployable
- Success Criteria: SC-001, SC-002, SC-005

**Phase 2 Scope**: User Story 3 (P2)
- Adds transparency feature for user engagement
- Depends on US1 & US2 for data availability
- Success Criteria: SC-003, SC-004

**Execution Order**:
1. Phase 1 (Setup) - Project structure preparation
2. Phase 2 (Foundational) - Core data model and helper functions
3. Phase 3 (US1) - Load best jokes on startup
4. Phase 4 (US2) - Convert feedback to ratings
5. Phase 5 (US3) - Query top/bottom jokes
6. Phase 6 (Polish) - Testing and documentation

**Parallel Opportunities**:
- Within US1 Phase: T009-T010 can run in parallel (factory.py and stats.py modifications)
- Within US2 Phase: T012-T013 can run in parallel (prompts.py and test case generation)
- Within US3 Phase: T016-T017 can run in parallel (cli interface and formatting)

---

## Phase 1: Setup

**Purpose**: Establish project structure and verify existing patterns

- [ ] T001 Review and verify existing agent state schema in `src/joro/agent/factory.py`
- [ ] T002 Review and verify existing FileSessionManager integration in `src/joro/agent/factory.py`
- [ ] T003 Review existing system prompt structure in `src/joro/config/prompts.py`
- [ ] T004 Create tests directory structure: `tests/unit/` and `tests/integration/`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Build core infrastructure needed by all user stories

- [ ] T005 Create new file `src/joro/agent/jokes.py` with module docstring and imports
- [ ] T006 Implement `get_top_jokes(n: int, ratings: list[dict]) -> list[dict]` in `src/joro/agent/jokes.py` that sorts ratings descending and returns top N
- [ ] T007 Implement `get_bottom_jokes(n: int, ratings: list[dict]) -> list[dict]` in `src/joro/agent/jokes.py` that sorts ratings ascending and returns bottom N
- [ ] T008 Implement `add_joke_rating(state: dict, joke_text: str, category: str, rating: int, feedback_text: str, sentiment_confidence: float) -> dict` in `src/joro/agent/jokes.py`
- [ ] T009 Implement `get_startup_context(state: dict) -> str` in `src/joro/agent/jokes.py` that formats top 20 jokes for context
- [ ] T010 [P] Extend agent state initialization in `src/joro/agent/factory.py`: add `"joke_ratings": []` field to `initial_state` dict in `create_joro_agent()`
- [ ] T011 [P] Extend `AgentStats` TypedDict in `src/joro/agent/stats.py` to include joke rating statistics extraction (e.g., `total_jokes_rated`, `average_rating`)

---

## Phase 3: User Story 1 - Load Best Jokes on Startup (P1)

**Story Goal**: Returning users automatically receive top 20 jokes in agent context at session start

**Independent Test Criteria**:
- New session loads agent without errors
- Agent context includes top jokes formatted properly
- System gracefully handles: no history, <20 jokes, >20 jokes

**Acceptance Scenarios**:
1. Returning user with 50+ rated jokes: top 20 loaded
2. Returning user with <20 jokes: all available loaded
3. New user with no history: system proceeds normally

---

### US1 Implementation Tasks

- [ ] T012 [US1] Modify system prompt in `src/joro/config/prompts.py`: add instruction that agent should reference user's previously favorite jokes when generating new ones
- [ ] T013 [P] [US1] Modify `create_joro_agent()` in `src/joro/agent/factory.py` to call `get_startup_context(initial_state)` and prepend result to system prompt
- [ ] T014 [US1] Add import statement for `get_startup_context` in `src/joro/agent/factory.py` from `joro.agent.jokes`
- [ ] T015 [US1] Verify startup loading in manual test: `make dev`, start session, confirm agent mentions prior preferences in response

**US1 Parallel Execution**: T012 and T013 can execute in parallel (different files, same goal)

---

## Phase 4: User Story 2 - Convert Feedback to Ratings (P1)

**Story Goal**: Every user feedback is converted to 1-10 rating via sentiment analysis and persisted automatically

**Independent Test Criteria**:
- Various feedback (positive, neutral, negative) produces appropriate ratings
- Ratings persist across session boundaries
- Confidence scores calculated and stored correctly

**Acceptance Scenarios**:
1. Positive feedback: rating 8-10 recorded
2. Neutral feedback: rating 5-6 recorded
3. Negative feedback: rating 1-3 recorded
4. Session end: ratings persisted to storage

---

### US2 Implementation Tasks

- [ ] T016 [US2] Extend system prompt in `src/joro/config/prompts.py`: add detailed instruction for rating extraction, e.g., "When user gives feedback, extract sentiment and state rating explicitly: 'I'd rate that an 8/10' or 'That sounds like a 5/10'"
- [ ] T017 [P] [US2] Create unit test file `tests/unit/test_joke_ratings.py` with test cases: `test_positive_feedback_rating`, `test_neutral_feedback_rating`, `test_negative_feedback_rating`, `test_rating_extraction_with_regex`
- [ ] T018 [US2] Implement rating extraction in `src/joro/agent/jokes.py`: create function `extract_rating_from_response(agent_response: str) -> tuple[int, float]` that uses regex to find "N/10" pattern and returns (rating, confidence)
- [ ] T019 [US2] Modify system prompt in `src/joro/config/prompts.py`: add instruction to call `jokes.add_joke_rating()` after feedback is processed with extracted rating
- [ ] T020 [US2] Create helper function `_recalculate_averages(state: dict) -> None` in `src/joro/agent/jokes.py` that updates `average_rating`, `preferred_categories`, `disliked_categories` after new rating added
- [ ] T021 [US2] Update `get_agent_stats()` in `src/joro/agent/stats.py` to include joke rating statistics in returned stats dict
- [ ] T022 [US2] Verify rating persistence in manual test: provide feedback in Joro, exit, restart, confirm rating still present in state

**US2 Parallel Execution**: T016 and T017 can execute in parallel (prompt update vs. test file creation)

---

## Phase 5: User Story 3 - Query Top/Bottom Jokes (P2)

**Story Goal**: Users can request ranked lists of best/worst jokes using natural language

**Independent Test Criteria**:
- Valid requests return correctly sorted jokes
- Edge cases handled (N > available, no data, invalid N)
- Results formatted and displayed properly
- Query time <1 second

**Acceptance Scenarios**:
1. User with 30+ jokes requests "top 5": 5 highest-rated jokes displayed descending
2. User with 30+ jokes requests "bottom 3": 3 lowest-rated jokes displayed ascending
3. User requests top N where N > available: all available returned
4. New user requests top/bottom: helpful message about no data

---

### US3 Implementation Tasks

- [ ] T023 [US3] Create unit test file `tests/unit/test_joke_queries.py` with test cases: `test_get_top_jokes_returns_sorted_descending`, `test_get_bottom_jokes_returns_sorted_ascending`, `test_get_top_N_exceeds_available`, `test_empty_ratings_list`
- [ ] T024 [US3] Extend system prompt in `src/joro/config/prompts.py`: add instruction to recognize "top N" and "bottom N" requests and call helper functions, e.g., "If user asks for top or bottom jokes, extract the number N and display their best/worst jokes"
- [ ] T025 [P] [US3] Modify `src/joro/cli/interface.py` `_conversation_loop()` method: add logic to detect top/bottom requests and delegate to jokes module (or let agent handle natively)
- [ ] T026 [P] [US3] Add function to `src/joro/cli/formatting.py`: `print_joke_list(jokes: list[dict], list_type: str) -> None` that displays jokes ranked with ratings, e.g., "1. [joke text] ⭐ Rating: 8/10"
- [ ] T027 [US3] Create integration test file `tests/integration/test_joke_learning.py` with test: `test_full_learning_cycle` that simulates user providing feedback, ratings stored, then requesting top/bottom jokes
- [ ] T028 [US3] Verify top/bottom query execution in manual test: `make dev`, provide several ratings, request "show me my top 3 jokes", confirm correct jokes displayed

**US3 Parallel Execution**: T025 and T026 can execute in parallel (CLI interface vs. formatting)

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, edge case handling, code review compliance

- [ ] T029 Verify all functions in `src/joro/agent/jokes.py` have type hints and docstrings (Constitutional II compliance)
- [ ] T030 Verify no hardcoded values in new code; all settings use environment variables or Config class (Constitutional IV compliance)
- [ ] T031 Verify all debug output uses `app_logger` instead of print statements (Constitutional III compliance)
- [ ] T032 Add error handling to `extract_rating_from_response()` in `src/joro/agent/jokes.py` for malformed input (e.g., confidence < 0.3, ask for clarification)
- [ ] T033 Add edge case handling to `get_top_jokes()` and `get_bottom_jokes()` in `src/joro/agent/jokes.py`: handle N=0, negative N, N > available gracefully
- [ ] T034 Test edge case: feedback with ambiguous sentiment (e.g., "ok") - verify agent asks for clarification instead of forcing low confidence rating
- [ ] T035 Test edge case: duplicate jokes with different ratings - verify system creates separate rating entries
- [ ] T036 Update `CLAUDE.md` with new `src/joro/agent/jokes.py` module documentation and usage examples
- [ ] T037 Run all unit and integration tests: `pytest tests/unit/ tests/integration/ -v`
- [ ] T038 Verify feature in full conversation flow: `make dev`, interact naturally, provide feedback, request top/bottom jokes, confirm end-to-end functionality
- [ ] T039 Code review: verify constitutional compliance (modular, typed, logged, configured, natural-language-based)
- [ ] T040 Create feature summary: document what was implemented, success criteria met, any deferred items

---

## Dependency Graph & Execution Scheduling

### Critical Path (Sequential Dependencies)

```
Phase 1 (Setup: T001-T004)
  ↓
Phase 2 (Foundational: T005-T011)
  ↓
Phase 3 (US1: T012-T015)
  ├→ Parallel: [T012, T013]
  └→ Sequential: T014 → T015
  ↓
Phase 4 (US2: T016-T022)
  ├→ Parallel: [T016, T017]
  ├→ Sequential: T018 → T019 → T020 → T021
  └→ T022 (manual verification)
  ↓
Phase 5 (US3: T023-T028)
  ├→ Parallel: [T025, T026]
  ├→ Sequential: T023 → T024 → T027 → T028
  ↓
Phase 6 (Polish: T029-T040)
```

### Parallel Execution Examples

**For Multi-Threaded Development**:

**Example 1 - Two Developers, Phase 2+3**:
- Developer A: Works on Phase 2 (T005-T011)
- Developer B: Waits for Phase 2, then starts Phase 3 (US1)
- After A completes Phase 2, both can begin:
  - Developer A: T012 (system prompt update)
  - Developer B: T013 (factory.py modification)
  - Merge results

**Example 2 - Two Developers, Phase 4+5**:
- Developer A: Completes US1 & US2 (T012-T022)
- Developer B: Starts US3 in parallel (T023-T028) once Phase 2 complete
- Both can test independently once code merged

---

## Testing Strategy

### Unit Tests (Included in Tasks)

- `tests/unit/test_joke_ratings.py`: Rating extraction and sentiment parsing
  - T017: Create test file with rating conversion tests
  - Run with: `pytest tests/unit/test_joke_ratings.py -v`

- `tests/unit/test_joke_queries.py`: Top/bottom sorting and edge cases
  - T023: Create test file with query tests
  - Run with: `pytest tests/unit/test_joke_queries.py -v`

### Integration Tests (Included in Tasks)

- `tests/integration/test_joke_learning.py`: Full learning cycle
  - T027: Create integration test simulating user interaction
  - Run with: `pytest tests/integration/test_joke_learning.py -v`

### Manual Tests (Verification Tasks)

- T015 (US1): Startup loading verification
- T022 (US2): Rating persistence verification
- T028 (US3): Top/bottom query verification
- T038 (Polish): Full conversation flow verification

---

## Success Criteria Mapping

| Success Criterion | Delivered By | Verified By |
|-------------------|--------------|------------|
| SC-001: Personalized jokes within 3 messages | US1 (T012-T015) | T015 manual test |
| SC-002: 95%+ feedback → rating conversion | US2 (T016-T022) | T017 unit tests, T022 manual |
| SC-003: Sub-second top/bottom queries | US3 (T023-T028) | T023 unit tests, T028 manual |
| SC-004: Accurate ranking | US3 (T023-T028) | T023 unit tests verify sorting |
| SC-005: Visual rating feedback | US2 (T016-T022) | T022 manual verification |
| SC-006: Improved preference alignment | Full feature (T001-T040) | T038 end-to-end test |

---

## File Manifest

### Modified Files

- `src/joro/agent/factory.py` - Extend state schema, load startup context
- `src/joro/config/prompts.py` - Add rating extraction instructions
- `src/joro/agent/stats.py` - Add joke rating statistics
- `src/joro/cli/interface.py` - Detect top/bottom queries
- `src/joro/cli/formatting.py` - Display joke lists
- `CLAUDE.md` - Update developer documentation

### New Files

- `src/joro/agent/jokes.py` - Core joke rating module
- `tests/unit/test_joke_ratings.py` - Rating tests
- `tests/unit/test_joke_queries.py` - Query tests
- `tests/integration/test_joke_learning.py` - Integration tests

---

## Notes

**Constitutional Compliance**: All tasks ensure:
- ✅ Modular Architecture (agent/ for state, cli/ for UI, config/ for behavior)
- ✅ Type Safety (type hints on all functions)
- ✅ Structured Logging (use app_logger, no print)
- ✅ Environment-Based Config (no hardcoded values)
- ✅ Natural Language Learning (sentiment-based, no explicit rating tool)

**Estimated Effort**:
- Setup (Phase 1): 1-2 hours
- Foundational (Phase 2): 2-3 hours
- US1 (Phase 3): 1-2 hours
- US2 (Phase 4): 2-3 hours
- US3 (Phase 5): 2-3 hours
- Polish (Phase 6): 2-3 hours
- **Total**: 10-16 hours (individual developer)

**MVP Delivery**: Phases 1-4 (US1 + US2) = 6-10 hours for core learning functionality
