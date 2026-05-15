"""
GitHub Utilities — Functions for interacting with the GitHub API.

Handles fetching PR diffs and posting review comments.
"""

import os
import httpx
from typing import Optional


def _get_headers() -> dict:
    """Build authorization headers for the GitHub API."""
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise RuntimeError(
            "GITHUB_TOKEN is not set. "
            "Please add it to your .env file or environment variables."
        )
    return {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


async def get_pr_diff(repo: str, pr_number: int) -> str:
    """Fetch the unified diff of a pull request.

    Parameters
    ----------
    repo : str
        Full repository name, e.g. ``"owner/repo"``.
    pr_number : int
        The pull request number.

    Returns
    -------
    str
        The raw unified diff text.
    """
    url = f"https://api.github.com/repos/{repo}/pulls/{pr_number}"
    headers = _get_headers()
    headers["Accept"] = "application/vnd.github.v3.diff"

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, headers=headers)
        response.raise_for_status()
        return response.text


async def get_pr_files(repo: str, pr_number: int) -> list[dict]:
    """Fetch the list of changed files in a pull request.

    Parameters
    ----------
    repo : str
        Full repository name, e.g. ``"owner/repo"``.
    pr_number : int
        The pull request number.

    Returns
    -------
    list[dict]
        A list of file objects with filename, status, patch, etc.
    """
    url = f"https://api.github.com/repos/{repo}/pulls/{pr_number}/files"
    headers = _get_headers()

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, headers=headers)
        response.raise_for_status()
        return response.json()


async def post_pr_comment(repo: str, pr_number: int, body: str) -> dict:
    """Post a comment on a pull request.

    Parameters
    ----------
    repo : str
        Full repository name, e.g. ``"owner/repo"``.
    pr_number : int
        The pull request number.
    body : str
        The markdown body of the comment.

    Returns
    -------
    dict
        The created comment object from the GitHub API.
    """
    url = f"https://api.github.com/repos/{repo}/issues/{pr_number}/comments"
    headers = _get_headers()

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            url, headers=headers, json={"body": body}
        )
        response.raise_for_status()
        return response.json()


async def get_pr_info(repo: str, pr_number: int) -> dict:
    """Fetch metadata about a pull request (title, author, description, etc.).

    Parameters
    ----------
    repo : str
        Full repository name, e.g. ``"owner/repo"``.
    pr_number : int
        The pull request number.

    Returns
    -------
    dict
        The pull request object from the GitHub API.
    """
    url = f"https://api.github.com/repos/{repo}/pulls/{pr_number}"
    headers = _get_headers()

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, headers=headers)
        response.raise_for_status()
        return response.json()
