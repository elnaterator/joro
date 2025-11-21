"""CLI formatting and display utilities for Joro the Jokester."""

from typing import AsyncIterator, Any
from joro.agent.stats import AgentStats


def print_welcome_message() -> None:
    """Display welcome message to the user."""
    print("\n" + "=" * 60)
    print("🎭  Welcome to Joro the Jokester!  🎭")
    print("=" * 60)
    print("\nI'm an AI comedian who loves making people laugh!")
    print("I'll learn what you like and get better over time.\n")
    print("Commands:")
    print("  - Just chat naturally to hear jokes")
    print("  - Ask me to 'rate' a joke or I'll offer the option")
    print("  - Type 'stats' to see my performance")
    print("  - Type 'exit', 'quit', or 'bye' to leave\n")
    print("=" * 60 + "\n")


def print_stats(stats: AgentStats) -> None:
    """Display agent statistics.

    Args:
        stats: Agent statistics dictionary
    """
    print("\n" + "=" * 60)
    print("📊  Joro's Stats  📊")
    print("=" * 60)
    print(f"Total jokes told: {stats['total_jokes_told']}")
    print(f"Total ratings received: {stats['total_ratings']}")

    if stats['total_ratings'] > 0:
        print(f"Average rating: {stats['average_rating']:.2f} ⭐")
    else:
        print("Average rating: N/A (no ratings yet)")

    if stats['preferred_categories']:
        print(f"Your favorite categories: {', '.join(stats['preferred_categories'])}")
    else:
        print("Your favorite categories: Not enough data yet")

    if stats['disliked_categories']:
        print(f"Categories to avoid: {', '.join(stats['disliked_categories'])}")

    print("=" * 60 + "\n")


def print_goodbye_message(stats: AgentStats) -> None:
    """Display goodbye message with stats.

    Args:
        stats: Agent statistics dictionary
    """
    print(f"\n🎭 Joro: Thanks for laughing with me! ")
    if stats['total_jokes_told'] > 0:
        print(f"We shared {stats['total_jokes_told']} jokes together!")
    print("Come back soon! 👋\n")


def print_joke_list(jokes: list[dict], list_type: str) -> None:
    """Display a ranked list of jokes with ratings.

    Args:
        jokes: List of joke dictionaries with at least 'joke_text' and 'rating' fields
        list_type: Type of list ("top" or "bottom") for display context
    """
    if not jokes:
        print("\n🎭  No jokes to display yet - keep rating to build your preferences!")
        return

    list_label = "Top Jokes" if list_type.lower() == "top" else "Bottom Jokes"
    emoji = "⭐" if list_type.lower() == "top" else "🎯"

    print(f"\n{emoji} {list_label} (ranked by your ratings):")
    print("=" * 70)

    for i, joke in enumerate(jokes, 1):
        joke_text = joke.get("joke_text", "N/A")
        rating = joke.get("rating", "N/A")
        stars = "⭐" * int(rating / 2) if isinstance(rating, int) else "⭐" * 5
        print(f"{i}. [{rating}/10] {stars}")
        print(f"   {joke_text}\n")

    print("=" * 70 + "\n")


class StreamEventHandler:
    """Handler for streaming agent events."""

    def __init__(self, show_debug_events: bool = True):
        """Initialize the event handler.

        Args:
            show_debug_events: Whether to show debug event information
        """
        self.show_debug_events = show_debug_events
        self.has_printed_text = False
        self.current_tool_name = None

    async def handle_events(self, event_stream: AsyncIterator[dict[str, Any]]) -> None:
        """Handle streaming events from the agent.

        Args:
            event_stream: Async iterator of agent events
        """
        async for event in event_stream:
            self._handle_event(event)

        # Add spacing after response
        if self.has_printed_text:
            print()  # Newline after streaming text
        print()  # Blank line for spacing

        # Reset state for next interaction
        self.has_printed_text = False
        self.current_tool_name = None

    def _handle_event(self, event: dict[str, Any]) -> None:
        """Handle a single event.

        Args:
            event: Event dictionary from agent
        """
        if self.show_debug_events:
            self._handle_debug_events(event)

        # Handle tool usage
        if "current_tool_use" in event and event["current_tool_use"].get("name"):
            tool_name = event["current_tool_use"]["name"]
            if tool_name != self.current_tool_name:
                self.current_tool_name = tool_name
                print(f"\n🔧 [Using tool: {tool_name}]", flush=True)

        # Stream text as it arrives
        if "data" in event:
            text_chunk = event["data"]
            print(text_chunk, end="", flush=True)
            self.has_printed_text = True

    def _handle_debug_events(self, event: dict[str, Any]) -> None:
        """Handle debug event information.

        Args:
            event: Event dictionary from agent
        """
        # Track event loop lifecycle
        if event.get("init_event_loop", False):
            print("\n🔄 [Event loop initialized]", flush=True)
        elif event.get("start_event_loop", False):
            print("▶️  [Event loop cycle starting]", flush=True)
        elif event.get("complete", False):
            print("\n✅ [Cycle completed]", flush=True)
        elif event.get("force_stop", False):
            reason = event.get('force_stop_reason', 'unknown reason')
            print(f"\n🛑 [Event loop force-stopped: {reason}]", flush=True)

        # Track when messages are created
        if "message" in event:
            role = event['message'].get('role', 'unknown')
            print(f"\n📬 [New message created: {role}]", flush=True)
