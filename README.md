# Splitwise Telegram Bot 🤖💰

A smart Telegram bot that helps you track expenses and automatically syncs with Splitwise. Add expenses through text or voice messages using natural language!

## ✨ Features

- **Natural Language Processing**: Just say "I paid 500 for dinner with Jamish"
- **Voice Message Support**: Send voice messages for hands-free expense entry
- **Splitwise Integration**: Automatically syncs expenses with your Splitwise account
- **Budget Tracking**: Set monthly budgets and get alerts at 50%, 80%, and 100%
- **Smart Contact Learning**: Bot learns your friends' names as you use it
- **Category Auto-Detection**: Automatically categorizes expenses (food, transport, etc.)
- **Balance Tracking**: Check who owes you money and vice versa
- **Monthly Summaries**: Detailed spending reports with category breakdowns

## 🚀 Quick Start

### 1. Get API Keys

**Telegram Bot Token:**

1. Message [@BotFather](https://t.me/botfather) on Telegram
2. Create a new bot with `/newbot`
3. Copy the bot token

**Splitwise API Key:**

1. Go to [Splitwise.com](https://secure.splitwise.com/apps)
2. Register a new application
3. Copy your API key

**Google Gemini API Key:**

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the API key

### 2. Installation

```bash
# Clone or download the project
git clone <repository-url>
cd splitwise-telegram-bot

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
```

### 3. Configuration

Edit the `.env` file with your API keys:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
SPLITWISE_API_KEY=your_splitwise_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
```

### 4. Run the Bot

```bash
python bot.py
```

### 5. Start Using

1. Find your bot on Telegram
2. Send `/start` to initialize
3. Try: "I paid 500 for lunch with Jamish"
4. Done! 🎉

## 💬 Usage Examples

### Text Messages

```
"I paid 500 for dinner with Jamish and Warden"
"Cab fare 200, split with Warden"
"Groceries 800 rupees"
"Jamish paid 1200 for movie tickets, split between him, me and Ali"
```

### Voice Messages

Just send a voice message saying:

> "Paid 250 rupees for auto, split with Warden"

### Commands

- `/balance` - Show current balances
- `/budget 10000` - Set monthly budget
- `/summary` - Monthly spending summary
- `/expenses` - Recent expenses list
- `/help` - Show help

### Natural Queries

```
"show balances"
"what's my spending this month"
"set budget to 15000"
"monthly summary"
```

## 🏗️ Project Structure

```
splitwise-telegram-bot/
├── bot.py                 # Main bot logic
├── voice_handler.py       # Voice transcription
├── expense_parser.py      # Natural language understanding
├── splitwise_api.py       # Splitwise integration
├── budget_tracker.py      # Budget management
├── database.py           # Local data storage
├── config.py             # Configuration
├── requirements.txt      # Dependencies
├── .env                  # API keys (create from .env.example)
└── README.md            # This file
```

## 🎯 Bot Commands

| Command            | Description                          |
| ------------------ | ------------------------------------ |
| `/start`           | Initialize bot and connect Splitwise |
| `/balance`         | Show who owes you money              |
| `/summary`         | Monthly spending summary             |
| `/budget [amount]` | Set monthly budget                   |
| `/expenses`        | List recent expenses                 |
| `/help`            | Show all commands                    |

## 🔧 Advanced Features

### Custom Splits

```
"Restaurant bill 1500, I paid. Jamish 500, Warden 700, me 300"
```

### Budget Alerts

- 50% spent: "💰 Budget Update!"
- 80% spent: "⚠️ Budget Alert!"
- 100% spent: "🚨 Budget Exceeded!"

### Category Detection

Automatically detects categories like:

- Food & Dining
- Transport
- Groceries
- Entertainment
- Utilities
- Medical

### Voice Processing

- Supports multiple languages
- Handles background noise
- Google Gemini Speech-to-Text (high accuracy)

## 🛠️ Troubleshooting

### Common Issues

**Bot not responding:**

- Check if bot token is correct
- Ensure bot is running (`python bot.py`)

**Splitwise not syncing:**

- Verify Splitwise API key
- Check if friends exist in Splitwise
- Bot will add expenses locally if Splitwise fails

**Voice messages not working:**

- Ensure FFmpeg is installed (`ffmpeg -version`)
- Check GEMINI_API_KEY is set in .env file
- Get API key from: https://aistudio.google.com/app/apikey
- Try shorter voice messages
- Speak clearly and avoid background noise

**Budget not tracking:**

- Expenses must have valid amounts
- Budget is per calendar month
- Use `/budget` to check current status

### Error Messages

| Error                                | Solution                                  |
| ------------------------------------ | ----------------------------------------- |
| "Couldn't connect to Splitwise"      | Check API key in .env file                |
| "Couldn't find [name] in friends"    | Add person as friend in Splitwise         |
| "I couldn't understand that expense" | Include amount and people in message      |
| "Please provide a valid amount"      | Use numbers like 500, ₹500, or 500 rupees |

## 🔒 Privacy & Security

- All data stored locally on your computer
- Only you can access your bot
- API keys kept in local .env file
- No data shared with third parties
- Voice messages processed via Google Gemini

## 📱 Example Conversation

```
You: Hey
Bot: 👋 Hi! I'm your expense manager.
     Connected to Splitwise ✓
     Send me expenses like: "I paid 500 for dinner with Jamish"

You: [Voice] "Paid 250 rupees for auto, split with Warden"
Bot: 🎤 Got it!
     💰 Expense Added!
     Amount: ₹250
     Category: Transport
     Split: You + Warden
     Warden owes you: ₹125
     ✅ Added to Splitwise

You: Show balances
Bot: 💳 Balance Summary
     Warden owes you: ₹125
     All settled with everyone else! 🎉
```

## 🤝 Contributing

Feel free to:

- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

## 📄 License

This project is open source. Feel free to use and modify as needed.

---

**Ready to track expenses like a pro?** 🚀

Start by setting up your API keys and running `python bot.py`!
