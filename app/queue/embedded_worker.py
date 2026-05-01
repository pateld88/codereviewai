import os
import signal
from redis import Redis
from rq import Worker
from app.config import settings


def start_worker():
    os.environ["OBJC_DISABLE_INITIALIZE_FORK_SAFETY"] = "YES"
    redis_conn = Redis.from_url(settings.redis_url)
    worker = Worker(
        ["reviews"],
        connection=redis_conn,
        disable_default_exception_handler=False,
    )
    # disable_default_exception_handler is needed for thread safety
    # Override signal handling to avoid main-thread-only restriction
    worker._install_signal_handlers = lambda: None
    worker.work()