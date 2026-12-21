import time
from questions.models import Question
import redis
from celery import shared_task
import httpx



#its like the pen pointing at the whiteboards door 
r = redis.Redis(host="localhost", port=6378, decode_responses=True)

EVENTS_TTL = 60 * 60  # keep a job's event log for 1 hour


def publish(job_id, event, data=""):
    """Append one event to the job's Redis Stream (an append-only log).

    The SSE view reads this log from the start, so a browser that connects
    late (or reconnects) still gets every event, in order.
    """
    key = f"job:{job_id}:events"
    r.xadd(key, {"event": event, "data": data}, maxlen=1000)
    r.expire(key, EVENTS_TTL)


#shared_task marks it as a celery task
@shared_task
def process_question(job_id):
    r.set(f"job:{job_id}:status", "running")
    for pct in range(10, 101, 10):#loop runs 10 times and writes 10 , 20 ,..100
        time.sleep(1)
        r.set(f"job:{job_id}:progress", pct)
    r.set(f"job:{job_id}:status", "done")
    q =Question.objects.get(id=job_id)
    q.status = "done"
    q.save()    


@shared_task(bind=True, max_retries=3) #register a celery task
def ask_analyst(self, job_id):
    try:
        if self.request.retries:
            # A previous attempt may have published half an answer: tell listeners to clear it.
            publish(job_id, "reset")
        r.set(f"job:{job_id}:status", "running")
        publish(job_id, "status", "running")
        with httpx.stream(
            "POST",
            "http://127.0.0.1:8002/ask",
            timeout=30.0
        ) as reply: 
        #celery worker makes a post req to fast api 
            reply.raise_for_status()
            event = ""
            words = []
            for line in reply.iter_lines():
                if line.startswith("event:"):
                    event = line.removeprefix("event:").strip()
                elif line.startswith("data:") and event == "message":
                    word = line.removeprefix("data:").strip()
                    words.append(word)
                    publish(job_id, "message", word)  # push each word the moment it arrives
            r.set(f"job:{job_id}:answer", " ".join(words))
            r.set(f"job:{job_id}:status", "done")
            publish(job_id, "done", "finished")
    except Exception as e:
        if self.request.retries < self.max_retries:
            r.set(f"job:{job_id}:status", "retrying")
            publish(job_id, "status", "retrying")
            raise self.retry(exc=e, countdown=2 ** self.request.retries)
        r.set(f"job:{job_id}:status", "error")
        r.set(f"job:{job_id}:answer", str(e))
        publish(job_id, "error", str(e))
