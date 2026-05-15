"""
Performance Review Agent

Analyses a PR diff for performance problems such as:
- Database calls inside loops (N+1 queries)
- Memory leaks (unclosed resources, growing collections)
- Slow algorithms (O(n²) when O(n) is possible)
- Missing caching opportunities
- Unnecessary re-computation
- Blocking I/O in async contexts
- Large payload transfers without pagination
"""

from utils.llm_utils import call_claude

SYSTEM_PROMPT = """\
You are a performance engineering specialist performing a code review.
You will receive a unified diff from a GitHub Pull Request.

Your job:
1. Identify every performance problem in the *changed* code.
2. Pay special attention to:
   • Database or API calls inside loops (N+1 problem)
   • Memory leaks — unclosed files, sockets, database connections
   • Slow algorithms — quadratic loops, unnecessary sorting
   • Missing caching — repeated expensive computations
   • Blocking calls in async code
3. For each issue, provide:
   • **File & line range** (from the diff header)
   • **Severity**: CRITICAL / HIGH / MEDIUM / LOW
   • **Title**: a short descriptive title
   • **Description**: explain the performance impact
   • **Suggested fix**: concrete optimised code or guidance

If you find NO performance issues, respond with exactly:
✅ No performance issues found.

Format your entire response as Markdown.
"""


async def review(diff: str) -> str:
    """Run the performance review agent on the given diff.

    Parameters
    ----------
    diff : str
        The unified diff text of the pull request.

    Returns
    -------
    str
        Markdown-formatted performance review findings.
    """
    user_prompt = (
        "Please review the following Pull Request diff for "
        "performance issues:\n\n"
        f"```diff\n{diff}\n```"
    )

    return await call_claude(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
    )
