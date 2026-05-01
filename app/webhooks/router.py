import hashlib
import hmac
import json
import logging

from fastapi import APIRouter, Header, HTTPException, Request

from app.config import settings
from app.queue.jobs import enqueue_review

logger = logging.getLogger(__name__)
router = APIRouter()


def verify_signature(payload: bytes, signature: str) -> bool:
    """Validate GitHub webhook signature (HMAC SHA-256)."""
    expected = "sha256=" + hmac.new(
        settings.github_webhook_secret.encode(),
        payload,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


@router.post("/github")
async def github_webhook(
    request: Request,
    x_github_event: str = Header(...),
    x_hub_signature_256: str = Header(...),
):
    payload = await request.body()

    if not verify_signature(payload, x_hub_signature_256):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")

    event = json.loads(payload)

    if x_github_event == "pull_request":
        action = event.get("action")
        if action in ("opened", "synchronize", "reopened"):
            pr = event["pull_request"]
            installation_id = event["installation"]["id"]
            repo_full_name = event["repository"]["full_name"]
            pr_number = pr["number"]

            logger.info(f"Queuing review for {repo_full_name}#{pr_number}")
            enqueue_review(
                installation_id=installation_id,
                repo_full_name=repo_full_name,
                pr_number=pr_number,
            )

    return {"status": "accepted"}
