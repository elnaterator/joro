"""Conversation validation for Joro the Jokester."""

from strands import Agent


def validate_conversation_history(agent: Agent) -> bool:
    """Validate that conversation history starts with a user message.

    AWS Bedrock requires conversations to start with a user message.
    This function checks if the loaded conversation history is valid.

    Args:
        agent: The Agent instance to validate

    Returns:
        True if conversation is valid or empty, False if invalid
    """
    # Get conversation messages
    messages = agent.messages

    # Empty conversation is valid
    if not messages:
        return True

    # Check if first message is from user
    first_message = messages[0]
    if first_message.get("role") != "user":
        return False

    return True
