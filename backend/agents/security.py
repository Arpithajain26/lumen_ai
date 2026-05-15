"""
Security Review Agent

Analyses a PR diff for security vulnerabilities such as:
- SQL / NoSQL injection
- Hardcoded secrets, API keys, tokens
- Insecure deserialization
- Path traversal / directory traversal
- Cross-site scripting (XSS) vectors
- Improper authentication / authorization checks
- Use of known-vulnerable dependencies
"""

from utils.llm_utils import call_claude

SYSTEM_PROMPT = """\
You are a senior application-security engineer performing a code review.
You will receive a unified diff from a GitHub Pull Request.

Your job:
1. Identify every security vulnerability or risky pattern in the *changed* code.
2. For each issue, provide:
   • **File & line range** (from the diff header)
   • **Severity**: CRITICAL / HIGH / MEDIUM / LOW
   • **Title**: a short descriptive title
   • **Description**: explain why it is dangerous
   • **Suggested fix**: concrete code or guidance to remediate

If you find NO security issues, respond with exactly:
✅ No security issues found.

Format your entire response as Markdown.
"""


async def review(diff: str) -> str:
    """Run the security review agent on the given diff.

    Parameters
    ----------
    diff : str
        The unified diff text of the pull request.

    Returns
    -------
    str
        Markdown-formatted security review findings.
    """
    user_prompt = (
        "Please review the following Pull Request diff for "
        "security vulnerabilities:\n\n"
        f"```diff\n{diff}\n```"
    )

    return await call_claude(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
    )
