import time
import jwt
import httpx
import os
import base64
from app.config import settings


def _generate_jwt() -> str:
    key_b64 = os.environ.get("GITHUB_PRIVATE_KEY_BASE64")
    if key_b64:
        private_key = base64.b64decode(key_b64).decode("utf-8")
    else:
        with open(settings.github_private_key_path, "r") as f:
            private_key = f.read()

    now = int(time.time())
    payload = {"iat": now - 60, "exp": now + 600, "iss": settings.github_app_id}
    return jwt.encode(payload, private_key, algorithm="RS256")


def get_installation_token(installation_id: int) -> str:
    """Exchange JWT for an installation access token."""
    app_jwt = _generate_jwt()
    url = f"https://api.github.com/app/installations/{installation_id}/access_tokens"
    resp = httpx.post(
        url,
        headers={
            "Authorization": f"Bearer {app_jwt}",
            "Accept": "application/vnd.github+json",
        },
    )
    resp.raise_for_status()
    return resp.json()["token"]


def get_pr_diff(token: str, repo_full_name: str, pr_number: int) -> str:
    """Fetch the raw unified diff for a PR."""
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}"
    resp = httpx.get(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github.v3.diff",
        },
    )
    resp.raise_for_status()
    return resp.text


def post_review_comments(
    token: str,
    repo_full_name: str,
    pr_number: int,
    commit_sha: str,
    comments: list[dict],
):
    """Post inline review comments on the PR."""
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}/reviews"
    body = {
        "commit_id": commit_sha,
        "event": "COMMENT",
        "comments": [
            {
                "path": c["path"],
                "line": c["line"],
                "body": c["body"],
            }
            for c in comments
        ],
    }
    resp = httpx.post(
        url,
        json=body,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        },
    )
    resp.raise_for_status()


def get_pr_head_sha(token: str, repo_full_name: str, pr_number: int) -> str:
    """Get the latest commit SHA of a PR."""
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}"
    resp = httpx.get(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        },
    )
    resp.raise_for_status()
    return resp.json()["head"]["sha"]
