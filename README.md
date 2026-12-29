# Bale Khameer Bot

A small Python bot for Bale Messenger. When someone sends the exact text `بگو خمیر`, the bot sends five separate messages, each containing 100 repetitions of `خمیر`.

## Features

- Works in private chats and groups where the bot can receive messages.
- Exact trigger: `بگو خمیر`.
- Five messages, 100 repetitions per message (500 total).
- Ignores messages sent by bots.
- Per-chat 30-second cooldown.
- Uses long polling, so no public web server or webhook is required.

## Deploy on Railway

1. Create a Railway project and deploy this GitHub repository.
2. Add a service variable named `BALE_BOT_TOKEN` containing the token from Bale's `@botfather`.
3. Railway detects the `Procfile` and runs `python main.py`. If needed, set the start command to `python main.py`.
4. Check the deployment logs. You should see `Bale Khameer bot is starting.`

Use a Railway Worker service if the interface asks for a service type. Keep the token in Railway Variables only; never commit it to GitHub.

## Group setup

Add the bot to the group. If it does not react to ordinary group messages, check the bot's group privacy/message access settings in Bale and grant the required permission. The bot cannot read messages that Bale does not deliver to it.

## Local run

```bash
pip install -r requirements.txt
```

Set `BALE_BOT_TOKEN` in your environment, then run:

```bash
python main.py
```

## Behavior and limits

The bot waits one second between its five outgoing messages and applies a 30-second cooldown per chat to reduce accidental flooding. It sends plain text and does not respond to partial matches or messages with extra words.
