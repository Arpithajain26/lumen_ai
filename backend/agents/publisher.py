"""
Publisher Agent

Responsible for posting the final review comment to the GitHub Pull Request.
This is the last step in the pipeline — it takes the Markdown comment
produced by the Writer agent and publishes it via the GitHub API.
"""

import logging
from utils.github_utils import post_pr_comment

logger = logging.getLogger(__name__)


async def publish(repo: str, pr_number: int, comment_body: str) -> dict:
    """Post the final review comment to the GitHub PR.

    Parameters
    ----------
    repo : str
        Full repository name, e.g. ``"owner/repo"``.
    pr_number : int
        The pull request number.
    comment_body : str
        The Markdown-formatted review comment to post.

    Returns
    -------
    dict
        The response from the GitHub API (created comment object).
    """
    logger.info(
        "Publishing review comment to %s #%d (%d chars)",
        repo,
        pr_number,
        len(comment_body),
    )

    result = await post_pr_comment(repo, pr_number, comment_body)

    comment_url = result.get("html_url", "unknown")
    logger.info("Review comment published: %s", comment_url)

    return result
