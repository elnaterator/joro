"""CLI interface for Joro the Jokester."""

import asyncio
import sys

from strands import Agent

from joro.agent import create_joro_agent, get_agent_stats
from joro.utils import app_logger
from .formatting import (
    print_welcome_message,
    print_stats,
    print_goodbye_message,
    StreamEventHandler
)


async def async_input(prompt: str) -> str:
    """Async wrapper for input() to allow async event loop to run.

    Args:
        prompt: Input prompt to display

    Returns:
        User input string
    """
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, input, prompt)


class JoroCLI:
    """Command-line interface for Joro the Jokester."""

    def __init__(self, show_debug_events: bool = True):
        """Initialize the CLI.

        Args:
            show_debug_events: Whether to show debug event information
        """
        self.agent: Agent | None = None
        self.event_handler = StreamEventHandler(show_debug_events=show_debug_events)
        self.exit_commands = ["exit", "quit", "bye", "goodbye"]
        self.stats_commands = ["stats", "statistics", "status"]

    async def run(self) -> None:
        """Run the main CLI application."""
        print_welcome_message()

        try:
            await self._initialize_agent()
        except Exception as e:
            app_logger.error(f"Failed to initialize agent: {e}", exc_info=True)
            print(f"\n❌ Error initializing Joro: {e}")
            print("Make sure your AWS credentials are configured and you have Bedrock access.")
            sys.exit(1)

        # Main conversation loop
        await self._conversation_loop()

    async def _initialize_agent(self) -> None:
        """Initialize the Joro agent."""
        print("Initializing Joro... ", end="", flush=True)
        self.agent = create_joro_agent()
        print("Ready!\n")

    async def _conversation_loop(self) -> None:
        """Main conversation loop."""
        assert self.agent is not None, "Agent must be initialized"

        while True:
            try:
                # Get user input
                user_input = (await async_input("You: ")).strip()

                if not user_input:
                    continue

                # Check for exit commands
                if user_input.lower() in self.exit_commands:
                    self._handle_exit()
                    break

                # Check for stats command
                if user_input.lower() in self.stats_commands:
                    self._handle_stats()
                    continue

                # Process message
                await self._process_message(user_input)

            except KeyboardInterrupt:
                print("\n\n🎭 Joro: Interrupted! Thanks for the laughs! 👋\n")
                app_logger.info("User interrupted the session")
                break
            except Exception as e:
                app_logger.error(f"Unexpected error in conversation loop: {e}", exc_info=True)
                print(f"\n❌ Unexpected error: {e}\n")
                continue

    def _handle_exit(self) -> None:
        """Handle exit command."""
        assert self.agent is not None
        stats = get_agent_stats(self.agent)
        print_goodbye_message(stats)
        app_logger.info("User exited the application")

    def _handle_stats(self) -> None:
        """Handle stats command."""
        assert self.agent is not None
        stats = get_agent_stats(self.agent)
        print_stats(stats)

    async def _process_message(self, user_input: str) -> None:
        """Process a user message.

        Args:
            user_input: User's message
        """
        assert self.agent is not None

        print("\nJoro: ", end="", flush=True)

        try:
            # Stream events from the agent
            event_stream = self.agent.stream_async(user_input)
            await self.event_handler.handle_events(event_stream)

        except Exception as e:
            app_logger.error(f"Error processing message: {e}", exc_info=True)
            print(f"Oops! Even comedians have technical difficulties sometimes! 😅")
            print(f"Error: {e}\n")


async def main_async(show_debug_events: bool = True) -> None:
    """Main entry point for the CLI application.

    Args:
        show_debug_events: Whether to show debug event information
    """
    cli = JoroCLI(show_debug_events=show_debug_events)
    await cli.run()


def main(show_debug_events: bool = True) -> None:
    """Synchronous entry point that runs the async main function.

    Args:
        show_debug_events: Whether to show debug event information
    """
    asyncio.run(main_async(show_debug_events=show_debug_events))
