import logging
from app.github.client import (
    get_installation_token,
    get_pr_diff,
    get_pr_head_sha,
    post_review_comments,
)
from app.reviewer.engine import review_diff
from app.db.queries import save_review

logger = logging.getLogger(__name__)


def run_review(installation_id: int, repo_full_name: str, pr_number: int):
    """
    Full review pipeline:
    1. Authenticate with GitHub
    2. Fetch PR diff
    3. Run LLM review
    4. Post inline comments
    5. Save to DB
    """
    logger.info(f"Starting review: {repo_full_name}#{pr_number}")

    try:
        token = get_installation_token(installation_id)
        diff = get_pr_diff(token, repo_full_name, pr_number)
        commit_sha = get_pr_head_sha(token, repo_full_name, pr_number)

        if not diff.strip():
            logger.info("Empty diff, skipping review")
            return

        comments = review_diff(diff)

        if comments:
            post_review_comments(token, repo_full_name, pr_number, commit_sha, comments)
            logger.info(f"Posted {len(comments)} comments on {repo_full_name}#{pr_number}")
        else:
            logger.info("No issues found — clean PR!")

        save_review(
            repo=repo_full_name,
            pr_number=pr_number,
            commit_sha=commit_sha,
            comment_count=len(comments),
            comments=comments,
        )

    except Exception as e:
        logger.error(f"Review failed for {repo_full_name}#{pr_number}: {e}", exc_info=True)
        raise
