"""
Writer Agent

Takes the structured JSON summary produced by the Summarizer agent and
transforms it into a polished, developer-friendly Markdown comment that
will be posted on the GitHub Pull Request.
"""

import json
from utils.llm_utils import call_claude

SYSTEM_PROMPT = """\
You are a technical writer who creates beautiful, clear GitHub PR review
comments.  You will receive a JSON object containing the combined results
of a multi-agent code review (security, quality, performance).

Produce a single Markdown comment that a developer will read on their PR.
Follow this structure exactly:

1. **Header** — Use a banner line like:
   `## 🤖 Lumen AI — Automated Code Review`

2. **Verdict badge** — Show the overall verdict prominently:
   - ✅ **APPROVE** — no blocking issues
   - ⚠️ **NEEDS CHANGES** — non-critical issues found
   - 🚨 **REQUEST CHANGES** — critical issues that must be fixed

3. **Summary table** — A compact Markdown table:
   | Category     | Issues | Critical | High | Medium | Low |
   Show totals row.

4. **Detailed findings** — For each category that has issues, include
   the full report under a collapsible `<details>` block with an
   appropriate emoji header.

5. **Footer** — A small italic line:
   `_Powered by Lumen AI — automated multi-agent code review_`

Make the output scannable, professional, and actionable.
Do NOT wrap the entire output in a code fence — output raw Markdown.
"""


async def write_review_comment(summary_json: str) -> str:
    """Convert a JSON summary into a polished Markdown PR comment.

    Parameters
    ----------
    summary_json : str
        The JSON string produced by the Summarizer agent.

    Returns
    -------
    str
        A Markdown-formatted PR review comment ready to post.
    """
    # Validate that the input is parseable JSON so we can give
    # Claude clean context.  If parsing fails we still pass the
    # raw string — Claude can handle it.
    try:
        parsed = json.loads(summary_json)
        pretty = json.dumps(parsed, indent=2)
    except json.JSONDecodeError:
        pretty = summary_json

    user_prompt = (
        "Here is the JSON summary of the multi-agent code review:\n\n"
        f"```json\n{pretty}\n```\n\n"
        "Please produce the final Markdown PR comment now."
    )

    return await call_claude(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
    )
