"""
magnus_bot.py — Magnus, a Discord bot that monitors your Anthropic API usage.

Commands:
  /usage        — Show current month's API usage stats
  /tips         — Get tips to reduce API usage
  /daily        — Show last 7 days of usage
  /setlimit <n> — Temporarily change the token limit Magnus watches against

Magnus also automatically checks usage every CHECK_INTERVAL_MINUTES and
sends an alert to DISCORD_ALERT_CHANNEL_ID if you're at 80% or 95%.

Setup:
  1. Copy .env.example to .env and fill in your values
  2. pip install -r requirements.txt
  3. python magnus_bot.py
"""

import os
import asyncio
import datetime
import logging

import discord
from discord.ext import commands, tasks
from dotenv import load_dotenv

from api_monitor import (
    get_usage_this_month,
    get_daily_usage_last_7_days,
    check_alert_level,
    format_usage_report,
    MONTHLY_TOKEN_LIMIT,
)
from usage_tips import get_tips_for_level

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("magnus")

DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN", "")
ALERT_CHANNEL_ID = int(os.getenv("DISCORD_ALERT_CHANNEL_ID", "0"))
ALERT_USER_ID = int(os.getenv("DISCORD_ALERT_USER_ID", "0"))
CHECK_INTERVAL_MINUTES = int(os.getenv("CHECK_INTERVAL_MINUTES", "60"))

if not DISCORD_BOT_TOKEN:
    raise RuntimeError(
        "DISCORD_BOT_TOKEN is not set. Copy .env.example → .env and add your token."
    )

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="/", intents=intents)

# Track the last alert level so we don't spam the same alert repeatedly.
_last_alert_sent: dict[str, str | None] = {"level": None}


# ── Slash commands ────────────────────────────────────────────────────────────

@bot.tree.command(name="usage", description="Show your Anthropic API usage for this month")
async def slash_usage(interaction: discord.Interaction):
    await interaction.response.defer()
    usage = get_usage_this_month()
    daily = get_daily_usage_last_7_days()
    report = format_usage_report(usage, daily)
    level = check_alert_level(usage)
    if level:
        report += "\n\n" + get_tips_for_level(level)
    await interaction.followup.send(report)


@bot.tree.command(name="tips", description="Get tips to reduce your Anthropic API usage")
async def slash_tips(interaction: discord.Interaction):
    usage = get_usage_this_month()
    level = check_alert_level(usage) or "ok"
    await interaction.response.send_message(get_tips_for_level(level))


@bot.tree.command(name="daily", description="Show API usage for the last 7 days")
async def slash_daily(interaction: discord.Interaction):
    await interaction.response.defer()
    daily = get_daily_usage_last_7_days()
    if not any(d["input_tokens"] + d["output_tokens"] for d in daily):
        await interaction.followup.send(
            "No usage logged in the last 7 days. "
            "Make sure you're calling `log_usage()` from api_monitor.py in your Anthropic code."
        )
        return

    lines = ["📅 **Daily API Usage (last 7 days)**\n"]
    for day in daily:
        total = day["input_tokens"] + day["output_tokens"]
        lines.append(
            f"• **{day['date']}** — {total:,} tokens "
            f"({day['requests']} request{'s' if day['requests'] != 1 else ''})"
        )
    await interaction.followup.send("\n".join(lines))


@bot.tree.command(name="setlimit", description="Change the monthly token limit Magnus watches")
async def slash_setlimit(interaction: discord.Interaction, tokens: int):
    global MONTHLY_TOKEN_LIMIT
    import api_monitor as _am
    _am.MONTHLY_TOKEN_LIMIT = tokens
    await interaction.response.send_message(
        f"✅ Monthly token limit updated to **{tokens:,}**. "
        "This resets when the bot restarts — update MONTHLY_TOKEN_LIMIT in .env to make it permanent."
    )


# ── Prefix commands (fallback for servers without slash command permissions) ──

@bot.command(name="usage")
async def prefix_usage(ctx: commands.Context):
    usage = get_usage_this_month()
    daily = get_daily_usage_last_7_days()
    report = format_usage_report(usage, daily)
    level = check_alert_level(usage)
    if level:
        report += "\n\n" + get_tips_for_level(level)
    await ctx.send(report)


@bot.command(name="tips")
async def prefix_tips(ctx: commands.Context):
    usage = get_usage_this_month()
    level = check_alert_level(usage) or "ok"
    await ctx.send(get_tips_for_level(level))


@bot.command(name="daily")
async def prefix_daily(ctx: commands.Context):
    daily = get_daily_usage_last_7_days()
    lines = ["📅 **Daily API Usage (last 7 days)**\n"]
    for day in daily:
        total = day["input_tokens"] + day["output_tokens"]
        lines.append(
            f"• **{day['date']}** — {total:,} tokens "
            f"({day['requests']} request{'s' if day['requests'] != 1 else ''})"
        )
    await ctx.send("\n".join(lines))


# ── Automatic background check ────────────────────────────────────────────────

@tasks.loop(minutes=CHECK_INTERVAL_MINUTES)
async def auto_check_usage():
    """Runs every CHECK_INTERVAL_MINUTES and alerts the channel if usage is high."""
    usage = get_usage_this_month()
    level = check_alert_level(usage)

    # Only send a new alert if the level has changed (avoid repeated spam)
    if level and level != _last_alert_sent["level"]:
        _last_alert_sent["level"] = level
        channel = bot.get_channel(ALERT_CHANNEL_ID)
        if channel is None:
            log.warning("Alert channel %s not found.", ALERT_CHANNEL_ID)
            return

        mention = f"<@{ALERT_USER_ID}>" if ALERT_USER_ID else ""
        report = format_usage_report(usage, get_daily_usage_last_7_days())
        tips = get_tips_for_level(level)

        emoji = "🚨" if level == "critical" else "⚠️"
        header = (
            f"{emoji} {mention} **Magnus Alert — API Usage {level.upper()}**\n\n"
            if mention
            else f"{emoji} **Magnus Alert — API Usage {level.upper()}**\n\n"
        )
        await channel.send(header + report + "\n\n" + tips)
        log.info("Sent %s alert to channel %s", level, ALERT_CHANNEL_ID)

    elif not level and _last_alert_sent["level"]:
        # Usage has dropped back below warning — clear the alert state
        _last_alert_sent["level"] = None


@auto_check_usage.before_loop
async def before_auto_check():
    await bot.wait_until_ready()


# ── Bot events ────────────────────────────────────────────────────────────────

@bot.event
async def on_ready():
    log.info("Magnus is online as %s (id=%s)", bot.user, bot.user.id)
    log.info(
        "Checking API usage every %d minute(s). Alert channel: %s",
        CHECK_INTERVAL_MINUTES,
        ALERT_CHANNEL_ID,
    )
    try:
        synced = await bot.tree.sync()
        log.info("Synced %d slash command(s).", len(synced))
    except Exception as exc:
        log.error("Failed to sync slash commands: %s", exc)

    auto_check_usage.start()


if __name__ == "__main__":
    bot.run(DISCORD_BOT_TOKEN)
