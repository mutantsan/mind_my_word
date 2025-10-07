# Mind My Word

A Telegram bot for learning and managing English vocabulary. Build your personal dictionary, add new words with definitions and examples, and review your vocabulary to improve your English skills.

## Features

- **Personal Dictionary**: Create and manage your own vocabulary collection
- **Word Management**: Add words with definitions and example sentences
- **User Registration**: Automatic user registration with timezone support
- **Review System**: Browse through your saved vocabulary
- **User-Friendly Interface**: Simple Telegram commands for easy interaction

## Bot Commands

- `/start` - Welcome message and get started
- `/add` - Add a new word to your dictionary
- `/review` - Review your saved vocabulary
- `/settings` - Configure bot settings
- `/cancel` - Cancel current operation

## Installation

### Prerequisites

- Python 3.11 or higher
- Telegram Bot Token (get one from [@BotFather](https://t.me/botfather))

### Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd mind_my_word
   ```

2. **Install dependencies**:
   ```bash
   pip install -e .
   ```

3. **Set up environment variables**:
   Create a `.env` file or set the following environment variable:
   ```bash
   export TELEGRAM_BOT_TOKEN="your_bot_token_here"
   ```

4. **Run the bot**:
   ```bash
   python bot.py
   ```

## Project Structure

```
mind_my_word/
├── bot.py              # Main bot entry point
├── pyproject.toml      # Project configuration
├── vocab.db           # SQLite database (created automatically)
├── app/
│   ├── __init__.py
│   ├── middleware.py   # Bot middleware functions
│   ├── model.py        # Database models (User, Dictionary, Word)
│   ├── utils.py        # Utility functions
│   └── handlers/       # Telegram command handlers
│       ├── __init__.py
│       ├── common.py   # Common commands (start, cancel)
│       └── register.py # User registration workflow
```

## Database Schema

The bot uses SQLite with the following models:

- **User**: Stores user information and timezone
- **Dictionary**: Personal vocabulary collection for each user
- **Word**: Individual vocabulary entries with term, definition, and examples

## Configuration

### Environment Variables

- `TELEGRAM_BOT_TOKEN`: Your Telegram bot token (required)

## Development

### Code Style

Use `ruff` to format and check code style:

```bash
ruff format . && ruff check . --fix
```

### Database

The bot automatically initializes the SQLite database on first run. The database file `vocab.db` will be created in the project root.

## Usage Example

1. Start a conversation with your bot on Telegram
2. Use `/start` to begin
3. Add words with `/add` command
4. Review your vocabulary with `/review`
5. Configure settings with `/settings`

## License

This project is licensed under the MIT License.
