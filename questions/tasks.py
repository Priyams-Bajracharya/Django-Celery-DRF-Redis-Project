import time
import redis
from celery import shared_task

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

@shared_task
def process_question(job_id):
    r.set(f"job:{job_id}:status", "running")
    for pct in range(10, 101, 10):
        time.sleep(1)
        r.set(f"job:{job_id}:progress", pct)
    r.set(f"job:{job_id}:status", "done")