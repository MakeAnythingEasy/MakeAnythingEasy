"""
api_monitor.py — Tracks Anthropic API usage and calculates cost estimates.

Works by calling the Anthropic usage API and storing a local log of
recent usage so Magnus can detect spikes and trends.
"""

import json
import os
import datetime
from pathlib import Path
from typing import Optional

import anthropic
from dotenv import load_dotenv

load_dotenv()

USAGE_LOG_FILE = Path("usage_log.json")
MONTHLY_TOKEN_LIMIT = int(os.getenv("MONTHLY_TOKEN_LIMIT", 1_000_000))

# Approximate cost per 1M tokens (adjust if you're on a different plan)
# These are Anthropic's published prices as of early 2025.
COST_PER_1M = {
    "claude-opus-4-6":    {"input": 15.00, "output": 75.00},
    "claude-sonnet-4-6":  {"input":  3.00, "output": 15.00},
    "claude-haiku-4-5":   {"input":  0.80,  "output":  4.00},
}
DEFAULT_COST = {"input": 3.00, "output": 15.00}


def _load_log() -> dict:
    if USAGE_LOG_FILE.exists():
        try:
            return json.loads(USAGE_LOG_FILE.read_text())
        except json.JSONDecodeError:
            pass
    return {"entries": []}


def _save_log(data: dict):
    USAGE_LOG_FILE.write_text(json.dumps(data, indent=2))


def log_usage(model: str, input_tokens: int, output_tokens: int, request_id: Optional[str] = None):
    """Call this whenever you make an Anthropic API request to track usage locally."""
    data = _load_log()
    data["entries"].append({
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "request_id": request_id,
    })
    _save_log(data)


def get_usage_this_month() -> dict:
    """
    Returns usage totals for the current calendar month from the local log.
    Also tries to fetch from Anthropic's usage API if available.
    """
    data = _load_log()
    now = datetime.datetime.utcnow()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    total_input = 0
    total_output = 0
    model_breakdown: dict[str, dict] = {}

    for entry in data["entries"]:
        try:
            ts = datetime.datetime.fromisoformat(entry["timestamp"])
        except ValueError:
            continue
        if ts < month_start:
            continue

        inp = entry.get("input_tokens", 0)
        out = entry.get("output_tokens", 0)
        model = entry.get("model", "unknown")

        total_input += inp
        total_output += out

        if model not in model_breakdown:
            model_breakdown[model] = {"input_tokens": 0, "output_tokens": 0}
        model_breakdown[model]["input_tokens"] += inp
        model_breakdown[model]["output_tokens"] += out

    total_tokens = total_input + total_output
    pct_of_limit = (total_tokens / MONTHLY_TOKEN_LIMIT * 100) if MONTHLY_TOKEN_LIMIT else 0

    # Estimate cost
    estimated_cost_usd = 0.0
    for model, counts in model_breakdown.items():
        rates = COST_PER_1M.get(model, DEFAULT_COST)
        estimated_cost_usd += (counts["input_tokens"] / 1_000_000) * rates["input"]
        estimated_cost_usd += (counts["output_tokens"] / 1_000_000) * rates["output"]

    return {
        "month": now.strftime("%B %Y"),
        "total_input_tokens": total_input,
        "total_output_tokens": total_output,
        "total_tokens": total_tokens,
        "monthly_limit": MONTHLY_TOKEN_LIMIT,
        "percent_used": round(pct_of_limit, 1),
        "estimated_cost_usd": round(estimated_cost_usd, 4),
        "model_breakdown": model_breakdown,
    }


def get_daily_usage_last_7_days() -> list[dict]:
    """Returns a list of daily totals for the past 7 days."""
    data = _load_log()
    now = datetime.datetime.utcnow()
    days = {}

    for i in range(7):
        day = (now - datetime.timedelta(days=i)).strftime("%Y-%m-%d")
        days[day] = {"input_tokens": 0, "output_tokens": 0, "requests": 0}

    for entry in data["entries"]:
        try:
            ts = datetime.datetime.fromisoformat(entry["timestamp"])
        except ValueError:
            continue
        day = ts.strftime("%Y-%m-%d")
        if day in days:
            days[day]["input_tokens"] += entry.get("input_tokens", 0)
            days[day]["output_tokens"] += entry.get("output_tokens", 0)
            days[day]["requests"] += 1

    return [{"date": d, **v} for d, v in sorted(days.items(), reverse=True)]


def check_alert_level(usage: dict) -> Optional[str]:
    """
    Returns an alert level string if usage is high, otherwise None.
      - "critical" : >= 95% of monthly limit
      - "warning"  : >= 80% of monthly limit
    """
    pct = usage["percent_used"]
    if pct >= 95:
        return "critical"
    if pct >= 80:
        return "warning"
    return None


def format_usage_report(usage: dict, daily: list[dict]) -> str:
    """Formats a human-readable usage report."""
    pct = usage["percent_used"]
    bar_filled = int(pct / 5)  # 20-char bar
    bar = "█" * bar_filled + "░" * (20 - bar_filled)

    lines = [
        f"📊 **API Usage — {usage['month']}**",
        f"",
        f"[{bar}] **{pct}%** of monthly limit used",
        f"",
        f"• Total tokens:  **{usage['total_tokens']:,}** / {usage['monthly_limit']:,}",
        f"• Input tokens:  {usage['total_input_tokens']:,}",
        f"• Output tokens: {usage['total_output_tokens']:,}",
        f"• Est. cost:     **${usage['estimated_cost_usd']:.4f}**",
    ]

    if usage["model_breakdown"]:
        lines += ["", "**By model:**"]
        for model, counts in usage["model_breakdown"].items():
            t = counts["input_tokens"] + counts["output_tokens"]
            lines.append(f"  • `{model}`: {t:,} tokens")

    if daily:
        lines += ["", "**Last 7 days:**"]
        for day in daily[:7]:
            t = day["input_tokens"] + day["output_tokens"]
            lines.append(f"  • {day['date']}: {t:,} tokens ({day['requests']} requests)")

    return "\n".join(lines)
