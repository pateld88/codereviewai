import logging
from app.db.database import SessionLocal
from app.db.models import Review

logger = logging.getLogger(__name__)


def save_review(
    repo: str,
    pr_number: int,
    commit_sha: str,
    comment_count: int,
    comments: list[dict],
):
    db = SessionLocal()
    try:
        review = Review(
            repo=repo,
            pr_number=pr_number,
            commit_sha=commit_sha,
            comment_count=comment_count,
            comments=comments,
        )
        db.add(review)
        db.commit()
        logger.info(f"Saved review for {repo}#{pr_number}")
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to save review: {e}")
        raise
    finally:
        db.close()


def get_reviews_for_repo(repo: str) -> list[Review]:
    db = SessionLocal()
    try:
        return db.query(Review).filter(Review.repo == repo).order_by(Review.created_at.desc()).all()
    finally:
        db.close()
