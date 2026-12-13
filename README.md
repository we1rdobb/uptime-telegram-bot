# Uptime Telegram Bot

A lightweight uptime monitor that checks websites and services on a schedule and sends Telegram alerts when something goes down or comes back up.

## Features

- Checks a list of URLs every N seconds (HTTP status + timeouts)
- Sends alerts via the Telegram Bot API (`sendMessage`)
- Alerts only on **state changes** (down → up, up → down), so no spam
- `/status` command replies with the current state of all resources (only to the owner's chat ID)
- Secrets live in `.env`, not in the code (`.env` is git-ignored)
- Runs in Docker with automatic restart (`restart: unless-stopped`)

## Example alerts

Messages are in Ukrainian:

```
🤖 Моніторинг запущено: 4 ресурс(и), перевірка кожні 60 с
🔴 https://example.com недоступний (ReadTimeout)
🟢 https://example.com знову працює (HTTP 200)
```

## Stack

Python 3.12 · requests · Telegram Bot API · Docker · Docker Compose

## Quick start

1. Create a bot with [@BotFather](https://t.me/BotFather) and copy the token.
2. Send any message to your bot, then get your chat ID (for example, from @userinfobot).
3. Copy the example config and fill in your values:
   ```bash
   cp .env.example .env
   ```
   ```
   TELEGRAM_TOKEN=<your bot token>
   TELEGRAM_CHAT_ID=<your chat id>
   URLS=https://google.com,https://example.com
   CHECK_INTERVAL=60
   ```
4. Run it:
   ```bash
   docker compose up -d --build
   docker logs -f uptime-monitor
   ```

## Configuration

| Variable | Description |
| --- | --- |
| `TELEGRAM_TOKEN` | Bot token from @BotFather |
| `TELEGRAM_CHAT_ID` | Your personal chat ID (not the bot's ID) |
| `URLS` | Comma-separated list of URLs to check |
| `CHECK_INTERVAL` | Seconds between checks (default 60) |

## Troubleshooting

- **No messages arrive, logs show `403 ... can't send messages to the bot`** — `TELEGRAM_CHAT_ID` is set to the bot's own ID (the number before `:` in the token). Use your personal chat ID instead.
- **`401 Unauthorized`** — the token is wrong or was revoked. Get the current one in @BotFather → `/mybots` → API Token.
- **Changed `.env`?** Recreate the container: `docker compose up -d --force-recreate`.

## Roadmap

- Ping (ICMP) and TCP port checks for internal hosts
- Response-time thresholds