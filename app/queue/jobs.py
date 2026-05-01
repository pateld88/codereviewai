import logging
from redis import Redis
from rq import Queue
from app.config import settings

logger = logging.getLogger(__name__)

redis_conn = Redis.from_url(settings.redis_url)
review_queue = Queue("reviews", connection=redis_conn)


def enqueue_review(installation_id: int, repo_full_name: str, pr_number: int):
    """Add a PR review job to the Redis queue."""
    review_queue.enqueue(
        "app.queue.tasks.run_review",
        installation_id=installation_id,
        repo_full_name=repo_full_name,
        pr_number=pr_number,
        job_timeout=300,
    )
    logger.info(f"Enqueued review: {repo_full_name}#{pr_number}")
