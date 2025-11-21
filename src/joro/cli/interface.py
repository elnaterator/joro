"""CLI interface for Joro the Jokester."""

import asyncio
import sys

from strands import Agent

from joro.agent import create_joro_agent, get_agent_stats
from joro.agent.jokes import extract_rating_from_response, add_joke_rating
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
        self.current_user_message: str = ""
        self.current_agent_response: str = ""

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

    async def _handle_events_with_capture(self, event_stream) -> None:
        """Handle streaming events while capturing agent response text.

        Args:
            event_stream: Async iterator of agent events
        """
        async for event in event_stream:
            # Capture text chunks for rating extraction
            if "data" in event:
                self.current_agent_response += event["data"]

            # Let the event handler process for display
            self.event_handler._handle_event(event)

        # Add spacing after response
        if self.event_handler.has_printed_text:
            print()
        print()

        # Reset event handler state
        self.event_handler.has_printed_text = False
        self.event_handler.current_tool_name = None

    def _process_agent_response(self) -> None:
        """Extract rating from agent response and save to state if found.

        Looks for X/10 pattern in agent's response and saves rating to agent state.
        """
        if not self.agent or not self.current_agent_response:
            return

        # Extract rating from agent response
        rating, confidence = extract_rating_from_response(self.current_agent_response)

        if rating is not None and confidence > 0.0:
            try:
                # Get current state as dict using agent.state.get()
                # AgentState doesn't support dict() conversion, use get() method
                current_state = {}
                for key in ['joke_ratings', 'average_rating', 'preferred_categories',
                           'disliked_categories', 'total_jokes_told', 'rating_history']:
                    value = self.agent.state.get(key)
                    if value is not None:
                        current_state[key] = value

                # Add rating to agent state
                # Use user message as feedback text and infer category from response
                updated_state = add_joke_rating(
                    state=current_state,
                    joke_text="User feedback",  # Placeholder - would need more context
                    category="general",  # Placeholder - would need inference
                    rating=rating,
                    feedback_text=self.current_user_message,
                    sentiment_confidence=confidence,
                )

                # Update agent state with modified state using set() method
                for key, value in updated_state.items():
                    self.agent.state.set(key, value)

                app_logger.info(f"Saved rating {rating}/10 with confidence {confidence:.2f}")
            except Exception as e:
                app_logger.error(f"Error saving rating: {e}", exc_info=True)

    async def _process_message(self, user_input: str) -> None:
        """Process a user message.

        Args:
            user_input: User's message
        """
        assert self.agent is not None

        print("\nJoro: ", end="", flush=True)

        try:
            # Store user message for rating extraction context
            self.current_user_message = user_input
            self.current_agent_response = ""

            # Stream events from the agent while capturing response text
            event_stream = self.agent.stream_async(user_input)
            await self._handle_events_with_capture(event_stream)

            # After response complete, try to extract and save rating
            if self.current_agent_response:
                self._process_agent_response()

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
