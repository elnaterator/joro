# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Joro the Jokester is an AI joke-telling application that uses AWS Bedrock and the Strands Agents Python SDK to create an interactive CLI comedian that learns user preferences over time.

**Current Version**: 0.1.0 (Phase 1 Complete - Professional refactored codebase)

## Development Commands

### Setup and Installation
```bash
# Install dependencies
uv sync

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### Running the Application
```bash
# Recommended: Use the joro command
uv run joro

# Or run directly
uv run python src/main.py

# Or with activated venv
joro
```

### AWS Configuration
The application requires AWS credentials with Bedrock access. Ensure credentials are configured via:
- AWS CLI: `aws configure`
- Environment variables: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`
- IAM role (if running on EC2/ECS)

Verify setup: `aws sts get-caller-identity`

## Architecture Overview

### Project Structure

```
src/joro/
├── agent/              # Agent creation and management
│   ├── factory.py     # Creates Bedrock models and agents
│   ├── validation.py  # Validates conversation history
│   └── stats.py       # Tracks agent statistics
├── cli/               # Command-line interface
│   ├── interface.py   # Main JoroCLI class and conversation loop
│   └── formatting.py  # Display utilities and StreamEventHandler
├── config/            # Configuration management
│   ├── settings.py    # Config class with validation
│   └── prompts.py     # System prompt definitions
├── tools/             # Custom tools (empty, ready for future)
└── utils/             # Utilities
    └── logging.py     # Structured logging
```

See [docs/STRUCTURE_SUMMARY.md](docs/STRUCTURE_SUMMARY.md) for detailed breakdown.

### Core Components

**src/joro/agent/factory.py** - Agent factory
- `create_bedrock_model()`: Configures BedrockModel with retry logic
- `create_conversation_manager()`: Sets up SlidingWindowConversationManager
- `create_session_manager()`: Configures FileSessionManager
- `create_joro_agent()`: Main factory function that validates conversation history
- Sets `callback_handler=None` to disable default stdout (we use StreamEventHandler)

**src/joro/agent/stats.py** - Statistics tracking
- `AgentStats` TypedDict for type safety
- `get_agent_stats()`: Extracts stats from agent state

**src/joro/agent/validation.py** - Conversation validation
- `validate_conversation_history()`: Ensures conversations start with user message (Bedrock requirement)

**src/joro/cli/interface.py** - CLI application
- `JoroCLI` class: Main application lifecycle
- `async_input()`: Async wrapper for user input
- Handles conversation loop, commands, error handling
- Pattern: Class-based async CLI

**src/joro/cli/formatting.py** - Display utilities
- `print_welcome_message()`: Welcome screen
- `print_stats()`: Statistics display
- `StreamEventHandler`: Reusable event processing class for streaming responses

**src/joro/config/settings.py** - Configuration
- `Config` class with `Final` type hints
- `Config.validate()`: Validates configuration values
- Loads from environment variables

**src/joro/config/prompts.py** - System prompts
- `JORO_SYSTEM_PROMPT`: Defines agent personality and behavior

**src/joro/utils/logging.py** - Structured logging
- `setup_logger()`: Creates configured loggers
- `app_logger`: Global application logger

### Key Design Patterns

**State Management**: Agent state tracks user preferences across sessions
- State schema: `total_jokes_told`, `preferred_categories`, `disliked_categories`, `rating_history`, `average_rating`
- State persists via FileSessionManager to `./sessions/` directory
- State updates happen through tool execution and helper functions

**Conversation Context**: Uses SlidingWindowConversationManager
- Keeps last 20 messages in context (configurable via window_size)
- Balances token usage with context retention

**Streaming Events**: StreamEventHandler pattern
- Handles streaming events from `agent.stream_async()`
- Processes text chunks, tool usage, lifecycle events
- Configurable debug output
- Maintains state between interactions

**Session Persistence**: FileSessionManager stores conversations
- Requires `session_id` (uses `AGENT_ID` from config)
- Sessions saved to `storage_dir` (default: `./sessions/`)
- Agent ID is `joro_v1` by default
- Enables multi-session learning

## Configuration Options

All configuration is environment-based (`.env` file or environment variables):

**AWS Settings**:
- `AWS_REGION`: Default `us-west-2`
- `BEDROCK_MODEL_ID`: Default `us.anthropic.claude-sonnet-4-v1:0` (cross-region inference profile format required for on-demand throughput)

**Model Parameters**:
- `TEMPERATURE`: 0.0-1.0, default `0.8` (higher = more creative)
- `MAX_TOKENS`: Default `2000`
- `STREAMING`: Default `false`

**Conversation Settings**:
- `MAX_CONVERSATION_MESSAGES`: Default `20` (maps to window_size in SlidingWindowConversationManager)

**Session Management**:
- `SESSION_DIRECTORY`: Default `./sessions`
- `AGENT_ID`: Default `joro_v1`

## Important Implementation Details

### Agent State Schema
The agent maintains state across conversations:
```python
{
    "total_jokes_told": int,
    "preferred_categories": list[str],
    "disliked_categories": list[str],
    "rating_history": list[dict],  # Each dict has "rating" and "category"
    "average_rating": float
}
```

### Natural Language Feedback
- No rating tool - agent learns from natural conversation
- Positive feedback → Agent notes preferences
- Negative feedback → Agent notes dislikes
- State updates tracked in `preferred_categories` and `disliked_categories`

### System Prompt Characteristics
The system prompt in `src/joro/config/prompts.py` defines Joro's personality:
- Family-friendly comedian
- Adapts to user preferences over time
- Multiple joke categories (puns, tech jokes, dad jokes, wordplay, etc.)
- Conversational and friendly tone
- Uses emoji sparingly
- Learns from natural conversation feedback
- Focuses on comedy rather than constantly seeking validation

### Boto Configuration
BedrockModel uses custom boto config:
- 3 retry attempts in standard mode
- 5s connect timeout
- 60s read timeout

## Development Phases

**Phase 1 (Complete - v0.1.0)**: Professional CLI with streaming
- ✅ Refactored to `src/` layout with proper package structure
- ✅ Streaming responses with `agent.stream_async()`
- ✅ Natural language feedback (no tools)
- ✅ Structured logging
- ✅ Conversation validation
- ✅ Type hints throughout

**Phase 2 (Planned)**: Enhanced learning with AWS Bedrock AgentCore
**Phase 3 (Planned)**: Web interface with React/Next.js
**Phase 4 (Planned)**: Advanced features (voice, images, social)

## Common Development Scenarios

### Adding a New Feature to CLI
1. Add handler method to `JoroCLI` class in `src/joro/cli/interface.py`
2. Add command detection in `_conversation_loop()`
3. Add display functions to `src/joro/cli/formatting.py` if needed

### Adding a New Tool (Future)
1. Create tool in `src/joro/tools/`
2. Add tool to tools list in `src/joro/agent/factory.py` `create_joro_agent()`
3. Update system prompt in `src/joro/config/prompts.py`

### Modifying Agent State Schema
1. Update `initial_state` in `src/joro/agent/factory.py` `create_joro_agent()`
2. Update `AgentStats` TypedDict in `src/joro/agent/stats.py` if exposing new fields
3. Update `get_agent_stats()` to include new fields

### Changing Model or Parameters
1. Update `.env` file or set environment variables
2. No code changes required (all config is environment-based)
3. Run `Config.validate()` if adding new config validation

### Modifying System Prompt
1. Edit `JORO_SYSTEM_PROMPT` in `src/joro/config/prompts.py`
2. Restart application (no other changes needed)

### Testing Different Models
Alternatives to Claude Sonnet 4 in `BEDROCK_MODEL_ID` (use inference profile format):
- `us.anthropic.claude-3-5-sonnet-20241022-v2:0` (Claude 3.5 Sonnet)
- `us.amazon.nova-pro-v1:0` (Nova Pro)
- `us.amazon.nova-lite-v1:0` (Nova Lite)

**Important**: Always use the cross-region inference profile format (`us.*`) for on-demand throughput. Direct model IDs will fail with a ValidationException.

## Dependencies

- **boto3**: AWS SDK for Bedrock API access
- **python-dotenv**: Environment variable management
- **strands-agents**: Agent framework (conversation, state, session management)
- **strands-agents-tools**: Tool decorator and utilities

Python version: 3.13+
Package manager: uv

## Code Organization Principles

### Module Responsibilities
- **agent/**: Everything related to agent creation and management
- **cli/**: Everything related to user interaction
- **config/**: All configuration and settings
- **utils/**: Cross-cutting concerns (logging, helpers)
- **tools/**: Future tool definitions

### Import Guidelines
- Use absolute imports: `from joro.config import config`
- Keep imports organized: stdlib, third-party, local
- Avoid circular dependencies

### Coding Standards
- Type hints on all functions
- Docstrings for all public functions and classes
- Use structured logging (`app_logger`) instead of print
- Handle errors specifically, not generically
- Validate configuration on startup

### File Naming
- Use descriptive names: `factory.py`, `validation.py`, `formatting.py`
- One primary class/concept per file
- Group related functionality in packages

## Testing Approach

While tests aren't written yet, the code is structured for testability:

```python
# Example test structure
tests/
├── test_agent/
│   ├── test_factory.py     # Test agent creation
│   ├── test_validation.py  # Test conversation validation
│   └── test_stats.py       # Test statistics
├── test_cli/
│   ├── test_interface.py   # Test JoroCLI class
│   └── test_formatting.py  # Test display functions
└── test_config/
    └── test_settings.py    # Test Config.validate()
```

## Documentation

- **README.md**: User-facing documentation
- **CLAUDE.md**: This file - developer guidance
- **docs/REFACTORING.md**: Detailed refactoring notes
- **docs/STRUCTURE_SUMMARY.md**: Quick reference guide
