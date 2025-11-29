import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))  # Adds /code to path

from backend.app.config import settings


import redis
from rq import Queue, Worker

from backend.app.config import settings

listen = ["emails"]

conn = redis.from_url(settings.redis_url)

if __name__ == "__main__":
    from backend.app.logger import setup_logging
    setup_logging()

    # Map queues to Redis connection
    queues = [Queue(name, connection=conn) for name in listen]

    worker = Worker(queues)
    worker.work()
    worker.work(with_scheduler=True)
