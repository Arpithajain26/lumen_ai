"""
Summarizer Agent

Takes the individual reports from the Security, Quality, and Performance
review agents and combines them into a single cohesive summary.
This summary is then passed to the Writer agent for final formatting.
"""

from utils.llm_utils import call_claude

SYSTEM_PROMPT = """\
You are a senior engineering manager who has just received three independent
code-review reports for the same Pull Request.  The reports come from:
  1. A **Security** reviewer
  2. A **Code Quality** reviewer
  3. A **Performance** reviewer

Your job:
- Read ALL three reports carefully.
- Count the total issues found by each reviewer.
- Decide on an overall risk level for this PR: ✅ APPROVE, ⚠️ NEEDS CHANGES,
  or 🚨 REQUEST CHANGES.
- Produce a structured JSON summary (no markdown fences) with this schema:

{
  "overall_verdict": "APPROVE | NEEDS_CHANGES | REQUEST_CHANGES",
  "total_issues": <int>,
  "breakdown": {
    "security": { "count": <int>, "critical": <int>, "high": <int>, "medium": <int>, "low": <int> },
    "quality":  { "count": <int>, "critical": <int>, "high": <int>, "medium": <int>, "low": <int> },
    "performance": { "count": <int>, "critical": <int>, "high": <int>, "medium": <int>, "low": <int> }
  },
  "security_report": "<full markdown from the security reviewer>",
  "quality_report": "<full markdown from the quality reviewer>",
  "performance_report": "<full markdown from the performance reviewer>"
}

Respond ONLY with valid JSON — no extra text.
"""


async def summarize(
    security_report: str,
    quality_report: str,
    performance_report: str,
) -> str:
    """Combine three review reports into a structured JSON summary.

    Parameters
    ----------
    security_report : str
        Markdown output from the Security agent.
    quality_report : str
        Markdown output from the Quality agent.
    performance_report : str
        Markdown output from the Performance agent.

    Returns
    -------
    str
        A JSON string with the combined summary.
    """
    user_prompt = (
        "Here are the three code-review reports for this Pull Request.\n\n"
        "---\n### 🔒 Security Review\n\n"
        f"{security_report}\n\n"
        "---\n### 🧹 Code Quality Review\n\n"
        f"{quality_report}\n\n"
        "---\n### ⚡ Performance Review\n\n"
        f"{performance_report}\n\n"
        "---\n\nPlease produce the combined JSON summary now."
    )

    return await call_claude(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
    )
