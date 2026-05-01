from redis import Redis
from rq import Worker
from app.config import settings

if __name__ == "__main__":
    redis_conn = Redis.from_url(settings.redis_url)
    worker = Worker(["reviews"], connection=redis_conn)
    worker.work()
