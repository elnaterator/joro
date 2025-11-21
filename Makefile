.PHONY: help dev test test-unit test-integration

# Default target - show help
.DEFAULT_GOAL := help

# Extract and display help text
help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "%-15s %s\n", $$1, $$2}'

# Development command
dev: ## Run Joro locally in development mode
	uv run joro

# Testing commands
test: test-unit test-integration ## Run all tests (unit + integration)

test-unit: ## Run unit tests only
	uv run pytest tests/unit/ -v

test-integration: ## Run integration tests only
	uv run pytest tests/integration/ -v
