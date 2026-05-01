import os
from redis import Redis
from rq import Worker
from app.config import settings


def start_worker():
    os.environ["OBJC_DISABLE_INITIALIZE_FORK_SAFETY"] = "YES"
    redis_conn = Redis.from_url(settings.redis_url)
    worker = Worker(["reviews"], connection=redis_conn)
    worker.work()