"""
Orchestrator Agent

The central coordinator that drives the entire review pipeline:

  1. Fetch the PR diff from GitHub
  2. Run Security, Quality, and Performance agents **concurrently**
  3. Pass results to the Summarizer agent
  4. Pass the summary to the Writer agent
  5. Hand the final comment to the Publisher agent
"""

import asyncio
import logging
import time

from utils.github_utils import get_pr_diff
from agents.security import review as security_review
from agents.quality import review as quality_review
from agents.performance import review as performance_review
from agents.summarizer import summarize
from agents.writer import write_review_comment
from agents.publisher import publish

logger = logging.getLogger(__name__)


async def run_review(repo: str, pr_number: int) -> dict:
    """Execute the full AI review pipeline for a pull request.

    Parameters
    ----------
    repo : str
        Full repository name, e.g. ``"owner/repo"``.
    pr_number : int
        The pull request number.

    Returns
    -------
    dict
        A result dict with keys: ``status``, ``comment_url``, ``duration_s``.
    """
    start = time.time()
    logger.info("Starting AI review for %s #%d", repo, pr_number)

    # ── Step 1: Fetch the diff ──────────────────────────────────────────
    logger.info("Fetching PR diff …")
    diff = await get_pr_diff(repo, pr_number)
    logger.info("Diff fetched: %d characters", len(diff))

    if not diff.strip():
        logger.warning("Empty diff — nothing to review.")
        return {
            "status": "skipped",
            "reason": "empty_diff",
            "duration_s": round(time.time() - start, 2),
        }

    # ── Step 2: Run the three review agents concurrently ────────────────
    logger.info("Running Security, Quality, and Performance agents …")
    security_result, quality_result, performance_result = await asyncio.gather(
        security_review(diff),
        quality_review(diff),
        performance_review(diff),
    )
    logger.info("All three review agents completed.")

    # ── Step 3: Summarize ───────────────────────────────────────────────
    logger.info("Summarizing results …")
    summary_json = await summarize(
        security_report=security_result,
        quality_report=quality_result,
        performance_report=performance_result,
    )

    # ── Step 4: Write the final PR comment ──────────────────────────────
    logger.info("Writing final review comment …")
    final_comment = await write_review_comment(summary_json)

    # ── Step 5: Publish to GitHub ───────────────────────────────────────
    logger.info("Publishing to GitHub …")
    publish_result = await publish(repo, pr_number, final_comment)

    duration = round(time.time() - start, 2)
    logger.info("Review pipeline complete in %.2fs", duration)

    return {
        "status": "completed",
        "comment_url": publish_result.get("html_url"),
        "duration_s": duration,
    }
