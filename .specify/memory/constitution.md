<!--
SYNC IMPACT REPORT - Constitution v1.0.0 Ratified
Version change: Template → v1.0.0 (Initial ratification)
Added principles:
  - Modular Architecture (new)
  - Type Safety (new)
  - Structured Logging & Observability (new)
  - Environment-Based Configuration (new)
  - Natural Language Learning (new)

Added sections:
  - Technology Stack & Dependencies
  - Development Workflow & Quality Gates

Templates updated:
  ✅ spec-template.md - verified (no changes needed)
  ✅ plan-template.md - verified (no changes needed)
  ✅ tasks-template.md - verified (no changes needed)

Commit message: docs: establish constitution v1.0.0 (modular, type-safe, observable CLI)
-->

# Joro the Jokester Constitution

## Core Principles

### I. Modular Architecture
Joro's codebase MUST maintain a clean separation of concerns across discrete modules:
- **agent/**: Agent creation, validation, and statistics
- **cli/**: Command-line interface and user interaction
- **config/**: Configuration management and system prompts
- **utils/**: Cross-cutting concerns (logging, helpers)
- **tools/**: Future tool definitions and extensions

Each module has a single responsibility. New features start in the appropriate module; avoid logic sprawl. No module may import circularly.

### II. Type Safety & Comprehensive Documentation
Every public function and class MUST include:
- Complete type hints (no implicit `Any`)
- Docstrings describing purpose, parameters, and return values
- Validation of inputs at module boundaries

Type hints prevent silent bugs and serve as executable documentation. Docstrings enable IDE support and reduce maintenance friction.

### III. Structured Logging & Observability
All debug output MUST use structured logging via the configured logger (`app_logger`), NOT `print()`.
- Logs MUST be human-readable and machine-parseable
- Debug events in streaming are configurable but MUST not clutter normal output
- Error handling MUST capture context (AWS error codes, configuration state, conversation state)

Observability enables production debugging and aids in learning system validation.

### IV. Environment-Based Configuration
Configuration MUST be sourced from environment variables or `.env` file at startup, NEVER hardcoded.
- AWS settings (region, model ID) are externalized
- Model parameters (temperature, max tokens) are externalized
- Session directory and agent ID are externalized
- `Config.validate()` MUST run at startup to catch misconfiguration early

This enables testing with different configurations and safe production deployment.

## Technology Stack & Dependencies

**Language & Runtime**:
- Python 3.13+ (minimum)
- Package manager: uv (for deterministic builds and fast dependency resolution)

**Core Libraries**:
- **boto3**: AWS SDK for Bedrock API access
- **python-dotenv**: Environment variable management
- **strands-agents**: Agent framework (conversation, state, session management)
- **strands-agents-tools**: Tool decorator and utilities

**AWS Services**:
- **Amazon Bedrock**: Large language model inference (Claude Sonnet 4 recommended)
- **Cross-region inference profiles** (format: `us.*`) required for on-demand throughput

**Design Patterns**:
- **SlidingWindowConversationManager**: Balances token usage with context retention (default window: 20 messages)
- **FileSessionManager**: Persists state to `./sessions/` directory by default
- **StreamEventHandler**: Reusable pattern for processing streaming events without blocking

## Development Workflow & Quality Gates

**Code Organization Standards**:
- Use absolute imports (e.g., `from joro.config import config`)
- Organize imports: stdlib, third-party, local
- One primary class/concept per file
- Use descriptive file names (e.g., `factory.py`, `validation.py`)

**Before Submitting Code**:
1. Run `uv sync` to ensure dependency consistency
2. Verify all functions have type hints and docstrings
3. Test with `uv run joro` manually to validate behavior
4. Check that configuration is externalized (no hardcoded values)
5. Verify structured logging is used (no print statements except in CLI prompt handling)

**Adding Features**:
- CLI features: Add to `JoroCLI` class in `src/joro/cli/interface.py`
- Display logic: Add to `src/joro/cli/formatting.py`
- Agent behavior: Modify system prompt in `src/joro/config/prompts.py`
- State tracking: Update agent state schema in `src/joro/agent/factory.py`
- Configuration: Update `.env.example` and `src/joro/config/settings.py`

**Agent State Schema** (canonical form):
```python
{
    "total_jokes_told": int,
    "preferred_categories": list[str],
    "disliked_categories": list[str],
    "rating_history": list[dict],  # Each dict: {"rating": int, "category": str}
    "average_rating": float
}
```

## Governance

**Constitution Authority**: This constitution supersedes all other informal practices and design discussions. It is the source of truth for architectural decisions and code organization.

**Amendment Process**:
1. Proposed amendments MUST document rationale (principle clarification, new discovery, phase requirement)
2. Version bumps follow semantic versioning:
   - **MAJOR**: Backward-incompatible principle removal/redefinition
   - **MINOR**: New principle or materially expanded guidance
   - **PATCH**: Clarifications, wording, typo fixes
3. Amendments MUST update all dependent templates (spec, plan, tasks)
4. A commit message MUST reference the constitution version and change rationale

**Compliance Verification**: Code review MUST verify:
- No circular imports
- All public functions typed and documented
- Structured logging used (no print except CLI prompts)
- Configuration externalized (no hardcoded values)
- New features assigned to correct module

**Reference Guidance**: Developers refer to `CLAUDE.md` for runtime implementation details, example commands, and troubleshooting. The constitution defines invariants; `CLAUDE.md` documents their expression.

**Version**: 1.0.0 | **Ratified**: 2025-11-09 | **Last Amended**: 2025-11-20
