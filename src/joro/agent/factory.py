"""Agent factory for creating and configuring Joro the Jokester."""

from strands import Agent
from strands.models import BedrockModel
from strands.agent.conversation_manager import SlidingWindowConversationManager
from strands.session import FileSessionManager
from botocore.config import Config as BotocoreConfig

from joro.config import config
from joro.utils import app_logger
from .validation import validate_conversation_history
from .jokes import get_startup_context


def create_bedrock_model() -> BedrockModel:
    """Create and configure the Bedrock model.

    Returns:
        Configured BedrockModel instance for AWS Bedrock Claude
    """
    # Custom boto config for better reliability
    boto_config = BotocoreConfig(
        retries={"max_attempts": 3, "mode": "standard"},
        connect_timeout=5,
        read_timeout=60
    )

    # Create Bedrock model
    bedrock_model = BedrockModel(
        model_id=config.BEDROCK_MODEL_ID,
        region_name=config.AWS_REGION,
        temperature=config.TEMPERATURE,
        streaming=config.STREAMING,
        max_tokens=config.MAX_TOKENS,
        boto_client_config=boto_config
    )

    app_logger.info(
        f"Created Bedrock model: {config.BEDROCK_MODEL_ID} in {config.AWS_REGION}"
    )

    return bedrock_model


def create_conversation_manager() -> SlidingWindowConversationManager:
    """Create conversation manager to maintain context.

    Returns:
        SlidingWindowConversationManager instance
    """
    return SlidingWindowConversationManager(
        window_size=config.MAX_CONVERSATION_MESSAGES
    )


def create_session_manager() -> FileSessionManager:
    """Create session manager for persistence.

    Returns:
        FileSessionManager instance
    """
    return FileSessionManager(
        session_id=config.AGENT_ID,
        storage_dir=config.SESSION_DIRECTORY
    )


def create_joro_agent() -> Agent:
    """Create and configure the Joro the Jokester agent.

    Returns:
        Fully configured Agent instance with:
        - Bedrock Claude model
        - Conversation history management
        - Session persistence
        - Initial state for tracking preferences
    """
    app_logger.info("Creating Joro the Jokester agent...")

    # Create components
    model = create_bedrock_model()
    conversation_manager = create_conversation_manager()
    session_manager = create_session_manager()

    # Initialize agent state
    initial_state = {
        "total_jokes_told": 0,
        "preferred_categories": [],
        "disliked_categories": [],
        "rating_history": [],
        "average_rating": 0.0,
        "joke_ratings": []
    }

    # Load best jokes from history for context priming
    startup_context = get_startup_context(initial_state)

    # Prepend startup context to system prompt
    # This provides agent with user's previously favorite jokes
    system_prompt = f"{startup_context}\n\n{config.SYSTEM_PROMPT}"

    # Create agent
    agent = Agent(
        model=model,
        system_prompt=system_prompt,
        conversation_manager=conversation_manager,
        session_manager=session_manager,
        agent_id=config.AGENT_ID,
        tools=[],  # No tools - ratings handled naturally in conversation
        state=initial_state,
        callback_handler=None  # Disable default printing to stdout
    )

    # Validate conversation history - Bedrock requires conversations start with user message
    if not validate_conversation_history(agent):
        app_logger.warning(
            "Invalid conversation history detected (must start with user message). "
            "Clearing conversation..."
        )
        print("⚠️  Invalid conversation history detected (must start with user message). Clearing conversation...")
        agent.messages.clear()

    app_logger.info("Agent created successfully")
    return agent
