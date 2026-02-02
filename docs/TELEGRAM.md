# Telegram Integration Guide

Complete guide for setting up Telegram notifications with Scout.

[← Back to README](../README.md) | [← Flags Reference](FLAGS.md) | [Output Formats →](OUTPUT.md)

---

## Table of Contents

1. [Overview](#overview)
2. [Creating a Telegram Bot](#creating-a-telegram-bot)
3. [Getting Your Chat ID](#getting-your-chat-id)
4. [Configuring Scout](#configuring-scout)
5. [Notification Types](#notification-types)
6. [Group Notifications](#group-notifications)
7. [Troubleshooting](#troubleshooting)

---

## Overview

Scout can send notifications to Telegram for:

- Scan start alerts
- Live domain discoveries (real-time)
- Scan completion summaries
- Result file attachments

---

## Creating a Telegram Bot

### Step 1: Open BotFather

1. Open Telegram
2. Search for `@BotFather`
3. Start a chat with BotFather

### Step 2: Create New Bot

Send this command:

```
/newbot
```

### Step 3: Name Your Bot

BotFather will ask for a name. Enter something like:

```
Scout Recon Bot
```

### Step 4: Set Username

Enter a username ending in `bot`:

```
scout_recon_bot
```

### Step 5: Copy the Token

BotFather will respond with your bot token:

```
1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
```

**Keep this token secret!**

---

## Getting Your Chat ID

### Method 1: Using IDBot

1. Search for `@userinfobot` on Telegram
2. Start a chat and send `/start`
3. The bot replies with your chat ID

### Method 2: Using Raw API

1. Send a message to your new bot
2. Visit this URL (replace TOKEN):

```
https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates
```

3. Find `"chat":{"id":` in the response:

```json
"chat": {
    "id": 123456789,
    "first_name": "Your Name",
    "type": "private"
}
```

Your chat ID is `123456789`

---

## Configuring Scout

### Edit scout.py

Open `scout.py` and find these lines near the top:

```python
TELEGRAM_BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
TELEGRAM_CHAT_ID = "YOUR_CHAT_ID_HERE"
```

Replace with your values:

```python
TELEGRAM_BOT_TOKEN = "1234567890:ABCdefGHIjklMNOpqrsTUVwxyz"
TELEGRAM_CHAT_ID = "123456789"
```

### Verify Configuration

Run a test scan:

```bash
python scout.py -d example.com -tg
```

You should receive a message in Telegram.

---

## Notification Types

### Standard Notification (`-tg`)

Sends:

- Scan start message
- Scan summary at end
- Output file (if generated)

```bash
scout -f domains.txt -l -tg
```

**Scan Start Message:**

```
🔍 Scout Scan Started

📊 Domains: 1500
⏰ Time: 2026-02-02 10:30:00
🖥️ Host: my-server
```

**Summary Message:**

```
📊 Scout Scan Complete

✅ Live: 1250
❌ Down: 250
📝 Total: 1500
⏱️ Duration: 45.32s
🚀 Rate: 33.1 domains/sec
```

### Live Notifications (`--tg-live`)

Sends a message for each live domain found:

```bash
scout -f domains.txt -l --tg-live
```

**Per-Domain Message:**

```
✅ https://example.com [200]
   🖥️ Server: nginx/1.18.0
   📍 IP: 93.184.216.34
   ⏱️ Time: 0.23s
```

**Warning:** For large scans, this generates many messages!

### Summary Only (`--tg-summary`)

Sends only the final summary:

```bash
scout -f domains.txt -l --tg-summary
```

### Combined Options

```bash
scout -f domains.txt -l -tg -o results.txt
```

This sends:

- Start notification
- Summary notification
- `results.txt` as attachment

---

## Group Notifications

Scout can send to Telegram groups or channels.

### Step 1: Add Bot to Group

1. Create a group or use existing
2. Add your bot as a member
3. Make bot an admin (for channels)

### Step 2: Get Group Chat ID

1. Add `@RawDataBot` to the group temporarily
2. It will show the group chat ID (negative number)
3. Remove RawDataBot

Group IDs are negative numbers like `-1001234567890`

### Step 3: Configure

```python
TELEGRAM_CHAT_ID = "-1001234567890"
```

---

## Troubleshooting

### "Telegram not configured"

Ensure you've replaced both placeholders:

```python
TELEGRAM_BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
TELEGRAM_CHAT_ID = "YOUR_CHAT_ID_HERE"
```

### No Messages Received

1. **Start the bot:** Send `/start` to your bot first
2. **Check token:** Ensure no extra spaces
3. **Check chat ID:** Verify it's correct
4. **Test manually:**

```bash
curl "https://api.telegram.org/botYOUR_TOKEN/sendMessage?chat_id=YOUR_CHAT_ID&text=test"
```

### 401 Unauthorized

Your bot token is invalid. Create a new bot with BotFather.

### 400 Bad Request

Chat ID is incorrect. Verify using the methods above.

### Messages Not Sending to Group

1. Bot must be admin in channels
2. Bot must be member of groups
3. Group ID must include the `-` prefix

### Rate Limiting

Telegram limits:

- 30 messages/second to same chat
- 20 messages/minute to same group

For large scans, use `--tg-summary` instead of `--tg-live`.

---

## Security Notes

1. **Never share your bot token**
2. **Don't commit tokens to git**
3. **Use environment variables for production:**

```python
import os
TELEGRAM_BOT_TOKEN = os.getenv("SCOUT_TG_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("SCOUT_TG_CHAT", "")
```

Then:

```bash
export SCOUT_TG_TOKEN="your_token"
export SCOUT_TG_CHAT="your_chat_id"
scout -f domains.txt -l -tg
```

---

[← Back to README](../README.md) | [← Flags Reference](FLAGS.md) | [Output Formats →](OUTPUT.md)
