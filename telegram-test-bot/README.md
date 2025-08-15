# Telegram Test Task Collection Bot

A Telegram bot designed to collect and manage test tasks from job candidates. The bot provides an interactive interface for candidates to submit their test assignments and for recruiters to review submissions.

## Features

- **Interactive Test Submission**: Candidates can submit test tasks through a guided conversation
- **File Upload Support**: Accepts various file types (PDF, DOC, ZIP, etc.)
- **Task Management**: Organize tasks by categories and difficulty levels
- **Admin Panel**: Recruiters can review submissions and manage candidates
- **Database Storage**: Persistent storage of all submissions and candidate data
- **Logging**: Comprehensive logging for debugging and monitoring

## Project Structure

```
telegram-test-bot/
├── src/
│   ├── handlers/          # Message and command handlers
│   ├── models/            # Data models and database schemas
│   ├── services/          # Business logic services
│   └── utils/             # Utility functions
├── config/                # Configuration files
├── data/                  # Database and data storage
├── logs/                  # Application logs
├── tests/                 # Test files
├── main.py               # Main application entry point
├── requirements.txt      # Python dependencies
└── .env.example         # Environment variables template
```

## Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd telegram-test-bot
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env file with your bot token and other settings
   ```

5. **Run the bot**:
   ```bash
   python main.py
   ```

## Environment Variables

Create a `.env` file with the following variables:

```
BOT_TOKEN=your_telegram_bot_token_here
ADMIN_USER_IDS=123456789,987654321
DATABASE_PATH=data/bot_database.db
LOG_LEVEL=INFO
```

## Usage

### For Candidates

1. Start a conversation with the bot
2. Use `/start` to begin the test submission process
3. Follow the guided prompts to submit your test task
4. Upload files when requested
5. Confirm your submission

### For Recruiters/Admins

1. Use `/admin` to access admin panel
2. Review pending submissions
3. Approve or reject submissions
4. Manage candidate information
5. Export data for analysis

## Bot Commands

- `/start` - Begin test submission process
- `/help` - Show help information
- `/status` - Check submission status
- `/admin` - Access admin panel (admin only)
- `/cancel` - Cancel current operation

## Development

### Running Tests
```bash
pytest tests/
```

### Code Style
The project follows PEP 8 guidelines. Use a linter like `flake8` or `black` for code formatting.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License.
