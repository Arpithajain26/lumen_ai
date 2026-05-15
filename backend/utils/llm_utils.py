"""
LLM Utilities — Async wrapper around the Anthropic Claude API.

Provides a single reusable helper that every review agent calls
to get a structured analysis from Claude.
"""

import os
import anthropic
from typing import Optional


# ---------------------------------------------------------------------------
# Client singleton – created lazily so the module can be imported without
# an API key present (useful for tests).
# ---------------------------------------------------------------------------
_client: Optional[anthropic.AsyncAnthropic] = None


def _get_client() -> anthropic.AsyncAnthropic:
    """Return (and lazily create) the async Anthropic client."""
    global _client
    if _client is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. "
                "Please add it to your .env file or environment variables."
            )
        _client = anthropic.AsyncAnthropic(api_key=api_key)
    return _client


async def call_claude(
    system_prompt: str,
    user_prompt: str,
    *,
    model: str = "claude-sonnet-4-20250514",
    max_tokens: int = 4096,
    temperature: float = 0.2,
) -> str:
    """Send a prompt to Claude and return the assistant's text response.

    Parameters
    ----------
    system_prompt : str
        Sets the persona / behavioural instructions for the model.
    user_prompt : str
        The actual content the model should analyse (e.g. a code diff).
    model : str
        The Anthropic model identifier to use.
    max_tokens : int
        Maximum number of tokens in the response.
    temperature : float
        Sampling temperature (lower = more deterministic).

    Returns
    -------
    str
        The text content of Claude's response.
    """
    client = _get_client()

    message = await client.messages.create(
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        system=system_prompt,
        messages=[
            {"role": "user", "content": user_prompt},
        ],
    )

    # Claude may return multiple content blocks; concatenate text blocks.
    return "".join(
        block.text for block in message.content if block.type == "text"
    )
