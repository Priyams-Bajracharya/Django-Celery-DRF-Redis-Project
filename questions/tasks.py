import time
import redis
from celery import shared_task
import httpx


#its like the pen pointing at the whiteboards door 
r = redis.Redis(host="localhost", port=6378, decode_responses=True)

#shared_task marks it as a celery task 
@shared_task
def process_question(job_id):
    r.set(f"job:{job_id}:status", "running")
    for pct in range(10, 101, 10):#loop runs 10 times and writes 10 , 20 ,..100
        time.sleep(1)
        r.set(f"job:{job_id}:progress", pct)
    r.set(f"job:{job_id}:status", "done")

@shared_task #register a celery task
def ask_analyst(job_id):
    try:
        answer = "" 
        with httpx.stream(
            "POST",
            "http://127.0.0.1:8002/ask"
        ) as reply: 
        #celery worker makes a post req to fast api 
            reply.raise_for_status()
            event = ""
            words = []
            for line in reply.iter_lines():
                if line.startswith("event:"):
                    event = line.removeprefix("event:").strip()
                elif line.startswith("data:") and event == "message":
                    words.append(line.removeprefix("data:"))
            r.set(f"job:{job_id}:answer", " ".join(words))
            r.set(f"job:{job_id}:status", "done")
    except Exception as e:
        r.set(f"job:{job_id}:status", "error")
        r.set(f"job:{job_id}:answer", str(e))
        
