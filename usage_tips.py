"""
usage_tips.py — Tips Magnus sends when API usage is getting high.
"""

TIPS_WARNING = """
⚠️ **You're at 80%+ of your monthly API limit. Here's how to reduce usage:**

**Quick wins:**
1. **Switch to a smaller model** — Use `claude-haiku-4-5` for simple tasks. It's ~10x cheaper than Sonnet and ~100x cheaper than Opus.
2. **Shorten your system prompts** — Every character in a system prompt is charged as input tokens on *every* request. Trim anything unnecessary.
3. **Cache repeated context** — If you send the same large block of text repeatedly (like a document or instructions), use **prompt caching** (`cache_control`) to avoid paying full price each time.
4. **Reduce max_tokens** — Set `max_tokens` to the smallest value that still gives you useful responses. Unused capacity isn't charged, but setting it too high can lead to verbose outputs.
5. **Batch similar requests** — Instead of 10 separate API calls, combine related questions into one message where possible.

**Longer-term fixes:**
6. **Add conversation trimming** — Cap conversation history to the last N messages so old context doesn't balloon token counts.
7. **Use streaming + early stopping** — Stream responses and stop early if you've got what you need.
8. **Log and audit** — Check `usage_log.json` to see which requests are the heaviest consumers.

Run `/usage` again after making changes to see the impact.
"""

TIPS_CRITICAL = """
🚨 **CRITICAL: You're at 95%+ of your monthly API limit!**

Immediate actions to avoid hitting the cap:

1. **Switch ALL requests to `claude-haiku-4-5`** — This is the fastest way to slash token costs right now.
2. **Pause non-essential automation** — Turn off any bots or scheduled tasks that make API calls until the month resets.
3. **Check for runaway loops** — Look at `usage_log.json` for any requests happening far too frequently.
4. **Upgrade your plan** — If this is legitimate usage you need, visit console.anthropic.com to increase your limit.

The monthly limit resets on the 1st of next month.
"""

TIPS_OK = """
✅ **Usage looks healthy.** Here are some tips to keep it that way:

• Use `claude-haiku-4-5` for classification, routing, and simple Q&A tasks.
• Use prompt caching for repeated large contexts (saves up to 90% on cached tokens).
• Monitor with `/usage` anytime, or I'll automatically alert you at 80% and 95%.
"""


def get_tips_for_level(level: str) -> str:
    """Return the right tips message based on alert level."""
    if level == "critical":
        return TIPS_CRITICAL
    if level == "warning":
        return TIPS_WARNING
    return TIPS_OK
