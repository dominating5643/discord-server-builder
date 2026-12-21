import logging
import os

import discord
from discord import app_commands
from discord.ext import commands

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
log = logging.getLogger("server_builder")

TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise RuntimeError(
        "DISCORD_TOKEN is missing. Set it as an environment variable before starting."
    )

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)
_commands_synced = False

TEMPLATES = {
    "gaming": [
        ("START HERE", [
            ("text", "welcome", "Welcome messages and server information."),
            ("text", "rules", "Read the community rules before chatting."),
            ("text", "announcements", "Important server announcements."),
        ]),
        ("COMMUNITY", [
            ("text", "general", "Talk with the community."),
            ("text", "looking-for-group", "Find teammates and parties."),
            ("text", "clips-and-screenshots", "Share your best moments."),
            ("text", "bot-commands", "Use server bots and commands here."),
        ]),
        ("VOICE CHANNELS", [
            ("voice", "General Voice", None),
            ("voice", "Squad 1", None),
            ("voice", "Squad 2", None),
        ]),
    ],
    "community": [
        ("START HERE", [
            ("text", "welcome", "Welcome to the community."),
            ("text", "rules", "Community rules and guidelines."),
            ("text", "announcements", "News and updates."),
        ]),
        ("COMMUNITY", [
            ("text", "general", "General conversation."),
            ("text", "introductions", "Introduce yourself."),
            ("text", "questions-and-help", "Ask the community for help."),
            ("text", "suggestions", "Share ideas and suggestions."),
            ("text", "media", "Photos, videos and other media."),
        ]),
        ("VOICE CHANNELS", [
            ("voice", "Lounge", None),
            ("voice", "Hangout 1", None),
        ]),
    ],
    "creator": [
        ("START HERE", [
            ("text", "welcome", "Welcome and useful links."),
            ("text", "rules", "Community rules."),
            ("text", "announcements", "Creator news and updates."),
        ]),
        ("CREATOR HUB", [
            ("text", "general", "Community chat."),
            ("text", "showcase", "Share your work and projects."),
            ("text", "feedback", "Get constructive feedback."),
            ("text", "collaborations", "Find people to work with."),
            ("text", "resources", "Useful tools and resources."),
        ]),
        ("VOICE CHANNELS", [
            ("voice", "Creator Lounge", None),
            ("voice", "Work Session", None),
        ]),
    ],
}


async def ensure_moderator_role(guild: discord.Guild) -> bool:
    if discord.utils.get(guild.roles, name="Moderator"):
        return False

    permissions = discord.Permissions(
        view_channel=True,
        read_message_history=True,
        send_messages=True,
        manage_messages=True,
        kick_members=True,
        moderate_members=True,
    )
    await guild.create_role(
        name="Moderator",
        permissions=permissions,
        colour=discord.Colour.blurple(),
        hoist=True,
        mentionable=False,
        reason="Created by Discord Server Builder",
    )
    return True


async def ensure_category(
    guild: discord.Guild, name: str
) -> tuple[discord.CategoryChannel, bool]:
    existing = discord.utils.get(guild.categories, name=name)
    if existing:
        return existing, False

    category = await guild.create_category(
        name=name,
        reason="Created by Discord Server Builder",
    )
    return category, True


async def ensure_channel(
    guild: discord.Guild,
    category: discord.CategoryChannel,
    channel_type: str,
    name: str,
    topic: str | None,
) -> bool:
    # Avoid duplicates even if a channel with this name is in another category.
    if discord.utils.get(guild.channels, name=name):
        return False

    if channel_type == "voice":
        await category.create_voice_channel(
            name=name,
            reason="Created by Discord Server Builder",
        )
    else:
        await category.create_text_channel(
            name=name,
            topic=topic,
            reason="Created by Discord Server Builder",
        )
    return True


@bot.event
async def on_ready():
    global _commands_synced
    if not _commands_synced:
        try:
            synced = await bot.tree.sync()
            _commands_synced = True
            log.info("Synced %s application command(s).", len(synced))
        except discord.HTTPException:
            log.exception("Could not sync application commands.")
    log.info("Logged in as %s", bot.user)


@bot.tree.command(
    name="setup",
    description="Create a ready-made channel and role structure.",
)
@app_commands.guild_only()
@app_commands.checks.has_permissions(manage_guild=True)
@app_commands.choices(
    template=[
        app_commands.Choice(name="Gaming server", value="gaming"),
        app_commands.Choice(name="Community server", value="community"),
        app_commands.Choice(name="Creator server", value="creator"),
    ]
)
async def setup_server(
    interaction: discord.Interaction,
    template: app_commands.Choice[str],
):
    await interaction.response.defer(ephemeral=True, thinking=True)
    guild = interaction.guild

    if guild is None:
        await interaction.followup.send(
            "This command only works inside a server.", ephemeral=True
        )
        return

    made_categories = 0
    made_channels = 0
    made_role = False

    try:
        made_role = await ensure_moderator_role(guild)

        for category_name, channels in TEMPLATES[template.value]:
            category, created = await ensure_category(guild, category_name)
            made_categories += int(created)

            for channel_type, channel_name, topic in channels:
                created_channel = await ensure_channel(
                    guild, category, channel_type, channel_name, topic
                )
                made_channels += int(created_channel)

        await interaction.followup.send(
            f"**{template.name} template created.**\n"
            f"Categories created: **{made_categories}**\n"
            f"Channels created: **{made_channels}**\n"
            f"Moderator role created: **{'yes' if made_role else 'already existed'}**\n\n"
            "Existing channels were not deleted or renamed.",
            ephemeral=True,
        )
    except discord.Forbidden:
        await interaction.followup.send(
            "Missing permissions. The bot needs Manage Channels and Manage Roles.",
            ephemeral=True,
        )
    except discord.HTTPException:
        log.exception("Discord API error while setting up guild %s", guild.id)
        await interaction.followup.send(
            "Discord returned an API error. Some items may already have been created; "
            "you can run /setup again.",
            ephemeral=True,
        )


@setup_server.error
async def setup_server_error(
    interaction: discord.Interaction,
    error: app_commands.AppCommandError,
):
    if isinstance(error, app_commands.MissingPermissions):
        message = "You need the Manage Server permission to use /setup."
    else:
        log.error("Slash command error: %s", error)
        message = "Something went wrong. Check the bot logs."

    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(message, ephemeral=True)


bot.run(TOKEN)
