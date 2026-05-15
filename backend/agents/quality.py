"""
Code Quality Review Agent

Analyses a PR diff for code quality issues such as:
- Poor naming conventions
- Missing or inadequate error handling
- Code duplication / DRY violations
- High cyclomatic complexity
- Missing type hints or docstrings
- Anti-patterns and code smells
- Dead code or unreachable branches
"""

from utils.llm_utils import call_claude

SYSTEM_PROMPT = """\
You are a principal software engineer performing a code-quality review.
You will receive a unified diff from a GitHub Pull Request.

Your job:
1. Identify code-quality issues in the *changed* code only.
2. For each issue, provide:
   • **File & line range** (from the diff header)
   • **Severity**: HIGH / MEDIUM / LOW
   • **Title**: a short descriptive title
   • **Description**: explain the quality concern
   • **Suggested fix**: concrete refactored code or guidance

Focus on maintainability, readability, and correctness — not style nit-picks.

If you find NO quality issues, respond with exactly:
✅ No code quality issues found.

Format your entire response as Markdown.
"""


async def review(diff: str) -> str:
    """Run the code-quality review agent on the given diff.

    Parameters
    ----------
    diff : str
        The unified diff text of the pull request.

    Returns
    -------
    str
        Markdown-formatted code quality findings.
    """
    user_prompt = (
        "Please review the following Pull Request diff for "
        "code quality issues:\n\n"
        f"```diff\n{diff}\n```"
    )

    return await call_claude(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
    )
