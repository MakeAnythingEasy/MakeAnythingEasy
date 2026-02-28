"""
example_usage.py — Shows how to wrap your existing Anthropic API calls
so that Magnus can track them automatically.

Replace your normal anthropic.Anthropic() calls with the tracked version below.
"""

import anthropic
from api_monitor import log_usage

client = anthropic.Anthropic()  # uses ANTHROPIC_API_KEY from .env


def chat(prompt: str, model: str = "claude-sonnet-4-6", max_tokens: int = 1024) -> str:
    """
    Drop-in replacement for a basic Anthropic message call.
    Automatically logs token usage so Magnus can track it.
    """
    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
    )

    # Log usage so Magnus can see it
    log_usage(
        model=response.model,
        input_tokens=response.usage.input_tokens,
        output_tokens=response.usage.output_tokens,
        request_id=response.id,
    )

    return response.content[0].text


if __name__ == "__main__":
    # Quick test — sends one message and prints usage
    from api_monitor import get_usage_this_month, format_usage_report, get_daily_usage_last_7_days

    print("Sending a test message...\n")
    reply = chat("Say hello in exactly 3 words.")
    print(f"Claude says: {reply}\n")

    usage = get_usage_this_month()
    daily = get_daily_usage_last_7_days()
    print(format_usage_report(usage, daily))
