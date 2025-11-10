#!/usr/bin/env python3
"""Entry point for Joro the Jokester application."""

from joro.cli import main

if __name__ == "__main__":
    # You can control debug events with an environment variable or argument
    # For now, we'll default to showing them
    main(show_debug_events=True)
