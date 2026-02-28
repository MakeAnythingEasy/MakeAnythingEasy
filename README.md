- 👋 Hi, I’m @MakeAnythingEasy
- 👀 I’m interested in AI, Automation
- 🌱 I’m currently learning LLM
- 💞️ I’m looking to collaborate on AI LLM
- 📫 How to reach me ...

---

# Magnus — Anthropic API Usage Monitor

Magnus is a Discord bot that watches your **Anthropic (Claude) API** usage and alerts you before you hit your monthly limit — with actionable tips to reduce usage fast.

## What Magnus does

| Feature | Details |
|---|---|
| **Usage tracking** | Logs every API call (tokens in/out, model, timestamp) |
| **Monthly summary** | Shows total tokens used vs. your limit, estimated cost, and per-model breakdown |
| **Daily breakdown** | Last 7 days of usage at a glance |
| **Auto alerts** | Pings you on Discord at **80%** (warning) and **95%** (critical) of your monthly limit |
| **Reduction tips** | Sends specific, actionable advice based on how urgent the situation is |

## Quick start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure your environment

```bash
cp .env.example .env
```

Edit `.env` and fill in:

| Variable | Where to get it |
|---|---|
| `ANTHROPIC_API_KEY` | console.anthropic.com → API Keys |
| `DISCORD_BOT_TOKEN` | discord.com/developers → Your App → Bot → Token |
| `DISCORD_ALERT_CHANNEL_ID` | Right-click a channel in Discord → Copy Channel ID |
| `DISCORD_ALERT_USER_ID` | Right-click your username in Discord → Copy User ID |
| `MONTHLY_TOKEN_LIMIT` | Your plan’s monthly token limit (default: 1,000,000) |

> Enable Developer Mode in Discord (Settings → Advanced → Developer Mode) to see Copy ID options.

### 3. Wrap your Anthropic API calls

```python
from api_monitor import log_usage

response = client.messages.create(model="claude-sonnet-4-6", ...)

# Add this line so Magnus can see the usage
log_usage(response.model, response.usage.input_tokens, response.usage.output_tokens)
```

Or use the ready-made `chat()` wrapper in `example_usage.py`.

### 4. Start Magnus

```bash
python magnus_bot.py
```

## Discord commands

| Command | What it does |
|---|---|
| `/usage` | Full usage report for this month |
| `/daily` | Last 7 days of daily usage |
| `/tips` | Reduction tips based on your current usage level |
| `/setlimit <tokens>` | Change the limit Magnus watches against |

## Files

```
├── magnus_bot.py      # Discord bot — run this
├── api_monitor.py     # Usage tracking and reporting logic
├── usage_tips.py      # Alert messages and reduction tips
├── example_usage.py   # Example of how to wrap your API calls
├── requirements.txt   # Python dependencies
└── .env.example       # Configuration template
```

<!---
MakeAnythingEasy/MakeAnythingEasy is a ✨ special ✨ repository because its `README.md` (this file) appears on your GitHub profile.
You can click the Preview link to take a look at your changes.
--->
