"""
Lumen AI — Automated Multi-Agent PR Review System

FastAPI application that listens for GitHub webhook events on pull requests
and triggers a 5-agent AI review pipeline.

Agents:
  1. Security Agent     — finds vulnerabilities
  2. Quality Agent      — checks code quality
  3. Performance Agent  — detects performance issues
  4. Summarizer Agent   — merges the three reports
  5. Writer Agent       — formats the final PR comment
  + Publisher module    — posts the comment to GitHub
"""

import os
import hmac
import hashlib
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from dotenv import load_dotenv

from agents.orchestrator import run_review

# ── Load environment variables ──────────────────────────────────────────────
load_dotenv()

# ── Logging ─────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(name)-28s │ %(levelname)-7s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("lumen_ai")


# ── Lifespan (startup / shutdown) ──────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Lumen AI server starting …")
    logger.info(
        "Webhook secret configured: %s",
        "yes" if os.getenv("GITHUB_WEBHOOK_SECRET") else "NO — signature verification disabled",
    )
    yield
    logger.info("Lumen AI server shutting down.")


# ── FastAPI app ─────────────────────────────────────────────────────────────
app = FastAPI(
    title="Lumen AI — PR Review System",
    description="Automated multi-agent code review powered by Claude",
    version="1.0.0",
    lifespan=lifespan,
)


# ── Helpers ─────────────────────────────────────────────────────────────────
def verify_signature(payload_body: bytes, signature_header: str | None) -> bool:
    """Verify the GitHub webhook HMAC-SHA256 signature."""
    secret = os.getenv("GITHUB_WEBHOOK_SECRET")
    if not secret:
        # If no secret is configured, skip verification (dev mode).
        return True
    if not signature_header:
        return False

    expected = "sha256=" + hmac.new(
        secret.encode(), payload_body, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature_header)


# ── Routes ──────────────────────────────────────────────────────────────────
@app.get("/")
async def root():
    """Health-check endpoint."""
    return {
        "service": "Lumen AI",
        "status": "running",
        "description": "Automated multi-agent PR review system",
    }


@app.post("/webhook")
async def github_webhook(request: Request):
    """Receive GitHub webhook events and trigger the review pipeline.

    Responds to ``pull_request`` events with actions ``opened``,
    ``synchronize``, and ``reopened``.
    """
    # ── Verify signature ────────────────────────────────────────────────
    body = await request.body()
    signature = request.headers.get("X-Hub-Signature-256")
    if not verify_signature(body, signature):
        raise HTTPException(status_code=401, detail="Invalid signature")

    # ── Parse event ─────────────────────────────────────────────────────
    event_type = request.headers.get("X-GitHub-Event", "")
    payload = await request.json()

    if event_type == "ping":
        return {"status": "pong"}

    if event_type != "pull_request":
        return {"status": "ignored", "reason": f"event type: {event_type}"}

    action = payload.get("action", "")
    if action not in ("opened", "synchronize", "reopened"):
        return {"status": "ignored", "reason": f"action: {action}"}

    # ── Extract PR info ─────────────────────────────────────────────────
    pr = payload.get("pull_request", {})
    repo = payload.get("repository", {}).get("full_name", "")
    pr_number = pr.get("number")

    if not repo or not pr_number:
        raise HTTPException(status_code=400, detail="Missing repo or PR number")

    logger.info(
        "Received PR event: %s #%d [%s] — %s",
        repo,
        pr_number,
        action,
        pr.get("title", ""),
    )

    # ── Run the review pipeline (fire-and-forget in background) ─────────
    # For a production system you'd use a task queue (Celery, etc.).
    # Here we run it inline so the caller can see the result.
    try:
        result = await run_review(repo, pr_number)
    except Exception as exc:
        logger.exception("Review pipeline failed for %s #%d", repo, pr_number)
        raise HTTPException(
            status_code=500,
            detail=f"Review pipeline error: {exc}",
        ) from exc

    return {"status": "ok", "review": result}


# ── Dev entry-point ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        reload=True,
    )
