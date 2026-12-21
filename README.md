# Discord Server Builder

A Discord bot that creates a starter channel structure from one of three templates.

## Templates
- **Gaming:** welcome, rules, announcements, general chat, LFG, media, bot commands and voice rooms.
- **Community:** welcome, rules, announcements, introductions, help, suggestions, media and voice rooms.
- **Creator:** welcome, rules, announcements, showcase, feedback, collaborations, resources and voice rooms.

The `/setup` command creates missing categories, channels and a Moderator role. It does not delete or rename existing channels and avoids creating duplicate channel names.

## Requirements
- Python 3.10+
- A Discord application and bot that you own
- `discord.py`

## Create and invite your bot
1. Open the [Discord Developer Portal](https://discord.com/developers/applications).
2. Create an application, open its **Bot** page and create/reset the bot token.
3. Keep the token secret. Never send it to anyone or commit it to GitHub.
4. In **OAuth2 → URL Generator**, select scopes `bot` and `applications.commands`.
5. Grant **Manage Channels**, **Manage Roles**, **View Channels**, **Send Messages**, and **Read Message History**.
6. Open the generated invite URL and add the bot to a server you own or administer.

## Install
Install Python 3.10 or newer, then run:

```bash
python -m pip install -r requirements.txt
```

Set an environment variable named `DISCORD_TOKEN` to your bot token. The included `.env.example` is a reference; the bot does not automatically load `.env` files.

## Start
```bash
python bot.py
```

Once the bot is online, use `/setup` in your server and choose a template. The person using the command must have **Manage Server** permission.

## Notes
- The bot must stay online to respond to slash commands.
- This project does not include free or paid hosting. Free hosting may sleep or have limits; do not promise 24/7 uptime.
- Test on a private server first.
- This is an MVP starter-structure tool, not a full moderation, ticketing or verification system.
