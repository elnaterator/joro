Joro the Jokester is an AI joke telling app that learns what you like and improves jokes over time.

## Tech Stack
* **AWS Bedrock** - Powers AI joke generation using Claude 4 Sonnet
* **Strands Agents Python SDK** - Manages conversation, state, and learning capabilities

## Features

✨ **AI-Powered Humor** - Uses advanced language models to generate creative, family-friendly jokes

🧠 **Learning Capability** - Remembers your preferences and improves over time based on your ratings

🎭 **Multiple Joke Categories** - Puns, tech jokes, dad jokes, one-liners, wordplay, and more

📊 **Performance Tracking** - View statistics on jokes told, ratings, and preferences

💾 **Session Persistence** - Your conversation history and preferences are saved between sessions

## Project Structure

```
joro/
├── src/
│   ├── joro/              # Main package
│   │   ├── agent/         # Agent creation and management
│   │   ├── cli/           # Command-line interface
│   │   ├── config/        # Configuration and prompts
│   │   ├── tools/         # Custom tools (future expansion)
│   │   └── utils/         # Utilities (logging, etc.)
│   └── main.py            # Application entry point
├── docs/                  # Technical documentation
├── sessions/              # User session data storage
├── .env.example           # Environment variable template
├── pyproject.toml         # Project configuration
└── README.md              # This file
```

> 📚 **For developers**: See [docs/STRUCTURE_SUMMARY.md](docs/STRUCTURE_SUMMARY.md) for detailed code organization

## Prerequisites

1. **Python 3.10+** installed
2. **uv** package manager ([install instructions](https://github.com/astral-sh/uv))
3. **AWS Account** with Bedrock access
4. **AWS Credentials** configured (see setup below)

## Setup

### 1. Clone and Install Dependencies

```bash
# Install dependencies with uv
uv sync
```

### 2. Configure AWS Credentials

You need AWS credentials with access to Amazon Bedrock. Choose one method:

**Option A: AWS CLI Configuration**
```bash
aws configure
# Enter your AWS Access Key ID, Secret Access Key, and region
```

**Option B: Environment Variables**
```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-west-2
```

**Option C: IAM Role** (if running on EC2/ECS)
- No configuration needed; the application will use the instance role

### 3. Request Bedrock Model Access

1. Go to the [AWS Bedrock Console](https://console.aws.amazon.com/bedrock/)
2. Navigate to "Model access" in the left sidebar
3. Request access to **Anthropic Claude Sonnet 4** (or your preferred model)
4. Wait for approval (usually immediate for most models)

**Note**: The application uses cross-region inference profiles (e.g., `us.anthropic.claude-sonnet-4-v1:0`) for on-demand throughput.

### 4. Configure Environment (Optional)

Copy the example environment file and customize if needed:

```bash
cp .env.example .env
# Edit .env to change model, region, or other settings
```

Available configuration options:
- `AWS_REGION` - AWS region (default: us-west-2)
- `BEDROCK_MODEL_ID` - Model to use (default: Claude 4 Sonnet)
- `TEMPERATURE` - Creativity level 0-1 (default: 0.8)
- `MAX_TOKENS` - Max response length (default: 2000)
- `STREAMING` - Enable streaming responses (default: false)
- `MAX_CONVERSATION_MESSAGES` - Conversation window size (default: 20)

## Usage

### Running the Application

```bash
# Method 1: Use the joro command (recommended)
uv run joro

# Method 2: Run directly
uv run python src/main.py

# Method 3: Activate venv first
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
joro
```

### Interacting with Joro

Once started, you'll see a welcome message. Here's what you can do:

**Basic Conversation**
```
You: Tell me a joke
Joro: Why don't programmers like nature? It has too many bugs! 🐛

You: Tell me another one about tech
Joro: [Generates a tech-related joke]
```

**Rating Jokes**
```
You: I'd rate that a 5!
Joro: [Acknowledges your feedback and learns from it]
```

> **Note**: Joro no longer uses a separate rating tool. Simply tell it naturally how you felt about a joke!

**View Statistics**
```
You: stats
📊  Joro's Stats  📊
Total jokes told: 15
Total ratings received: 8
Average rating: 4.25 ⭐
Your favorite categories: tech, puns
```

**Exit**
```
You: exit
🎭 Joro: Thanks for laughing with me! We shared 15 jokes together!
Come back soon! 👋
```

## How It Works

### Architecture

1. **User Input** → CLI interface (`src/joro/cli/`)
2. **Agent Processing** → Strands Agent with conversation management (`src/joro/agent/`)
3. **Model Inference** → AWS Bedrock (Claude Sonnet 4 or Nova)
4. **Response Generation** → Streamed and displayed in real-time
5. **State Management** → Preferences stored in agent state
6. **Session Persistence** → Conversation saved to filesystem (`sessions/`)

### Learning System

Joro learns from your natural conversation:

- **Positive feedback** → Notes what you enjoy
- **Negative feedback** → Remembers what to avoid
- **Over time** → Adapts joke selection based on your preferences

The agent maintains state across sessions including:
- Total jokes told
- Preferred joke categories
- Disliked categories
- Rating history
- Average ratings

## Phases

### Phase 1: Simple CLI Chat Interface ✅ **COMPLETE**

Features implemented:
- ✅ Professional package structure with `src/` layout
- ✅ Streaming responses with real-time output
- ✅ Agent with personality and learning
- ✅ Joke generation using AWS Bedrock
- ✅ Conversation history (sliding window)
- ✅ State tracking (preferences, ratings)
- ✅ Natural language feedback (no tools needed)
- ✅ Session persistence (file-based)
- ✅ Statistics display
- ✅ Structured logging

### Future Phases (Coming Soon)

**Phase 2: Enhanced Learning**
- Long-term memory with AWS Bedrock AgentCore
- Category-based joke recommendations
- Personalized joke styles
- Multi-user support

**Phase 3: Web Interface**
- React/Next.js frontend
- User authentication
- Joke history browsing
- Share jokes feature

**Phase 4: Advanced Features**
- Voice interaction
- Image-based jokes (with vision models)
- Joke competitions
- Social features

## Troubleshooting

### "Error initializing Joro"

**Problem**: AWS credentials not configured or Bedrock access denied

**Solutions**:
1. Verify AWS credentials: `aws sts get-caller-identity`
2. Check Bedrock model access in AWS Console
3. Ensure your IAM user/role has `bedrock:InvokeModel` permission

### "Rate limit exceeded"

**Problem**: Too many requests to Bedrock API

**Solutions**:
1. Wait a few moments and try again
2. Request quota increase in AWS Service Quotas console
3. Reduce conversation frequency

### "Module not found"

**Problem**: Dependencies not installed

**Solution**:
```bash
uv sync
```

### Sessions not persisting

**Problem**: Session directory not writable

**Solution**:
```bash
# Ensure sessions directory exists and is writable
mkdir -p sessions
chmod 755 sessions
```

## Cost Considerations

AWS Bedrock pricing is based on:
- **Input tokens**: Text sent to the model
- **Output tokens**: Text generated by the model

**Estimated costs** (as of 2025):
- Claude 4 Sonnet: ~$3 per million input tokens, ~$15 per million output tokens
- Average joke conversation: ~500 tokens total
- **Cost per joke session**: < $0.01

💡 **Tip**: Use the `TEMPERATURE` setting to control response length and creativity (higher = longer responses = more cost)

## Development

### Project Organization

The codebase follows a modular structure:
- **`src/joro/agent/`** - Agent creation, validation, stats
- **`src/joro/cli/`** - User interface and formatting
- **`src/joro/config/`** - Settings and prompts
- **`src/joro/utils/`** - Logging and utilities

See [docs/STRUCTURE_SUMMARY.md](docs/STRUCTURE_SUMMARY.md) for details.

### Adding New Features

1. **Configuration**: Update `src/joro/config/settings.py` and `.env.example`
2. **Agent Behavior**: Modify system prompt in `src/joro/config/prompts.py`
3. **CLI Features**: Add to `src/joro/cli/interface.py`
4. **Tools**: Add to `src/joro/tools/` (if needed in future)

### Testing

```bash
# Run the application
uv run joro

# Test with different models (edit .env or set environment variable)
BEDROCK_MODEL_ID=us.amazon.nova-pro-v1:0 uv run joro

# Test with higher creativity
TEMPERATURE=0.9 uv run joro

# Hide debug events
uv run python src/main.py  # Edit to set show_debug_events=False
```

**Note**: Always use cross-region inference profile IDs (format: `us.*`) when specifying models.

### Code Quality

The codebase includes:
- ✅ Type hints throughout
- ✅ Comprehensive docstrings
- ✅ Structured logging
- ✅ Error handling
- ✅ Configuration validation

See [docs/REFACTORING.md](docs/REFACTORING.md) for refactoring details.

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - feel free to use this project for learning and fun!

## Acknowledgments

- **AWS Bedrock** for providing powerful AI models
- **Strands** for the excellent agent framework
- **Anthropic** for Claude 4 Sonnet

---

Made with 🎭 and ☕ by developers who love to laugh!