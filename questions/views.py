from django.shortcuts import render

# Create your views here.
import time 
import httpx 
import uuid
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.renderers import BaseRenderer, JSONRenderer

from django.http import StreamingHttpResponse

from .serializers import QuestionSerializer
from .tasks import ask_analyst, r

from .models import Question


class QuestionCreateView(APIView):
  permission_classes = [IsAuthenticated]
  def post(self,request):
    serializer = QuestionSerializer(data =request.data)
    serializer.is_valid(raise_exception=True)

    q=Question.objects.create(text=serializer.validated_data["text"])
    job_id = q.id
    r.set(f"job:{job_id}:question",serializer.validated_data["text"])
    r.set(f"job:{job_id}:status","queued")
    ask_analyst.delay(job_id)

    return Response({"job_id":job_id},status=status.HTTP_202_ACCEPTED)

class QuestionStatusView(APIView):
  permission_classes = [IsAuthenticated]
  def get(self, request, job_id):
    status_value = r.get(f"job:{job_id}:status")
    if status_value is None:
      return Response({"detail": "job not found"}, status=status.HTTP_404_NOT_FOUND)
    return Response({
      "job_id": job_id,
      "status": status_value,
      "answer": r.get(f"job:{job_id}:answer"),
    })

def sse(event, data="", id=None):
  """Format one SSE message. Multi-line data needs one `data:` line per line."""
  lines = []
  if id:
    lines.append(f"id: {id}")
  lines.append(f"event: {event}")
  lines.extend(f"data: {part}" for part in str(data).splitlines() or [""])
  return "\n".join(lines) + "\n\n"


class EventStreamRenderer(BaseRenderer):
  """Lets DRF accept `Accept: text/event-stream` (otherwise it answers 406).

  Successful streams skip renderers entirely; this only formats DRF's own
  error bodies (401, 404) as an SSE `error` event.
  """
  media_type = "text/event-stream"
  format = "sse"

  def render(self, data, accepted_media_type=None, renderer_context=None):
    detail = data.get("detail", data) if isinstance(data, dict) else data
    return sse("error", detail).encode()


class QuestionStreamView(APIView):
  permission_classes = [IsAuthenticated]
  renderer_classes = [JSONRenderer, EventStreamRenderer]

  STREAM_LIMIT = 5 * 60   # never hold a connection longer than 5 minutes
  BLOCK_MS = 15_000       # wait up to 15s for a new event, then send a keep-alive

  def get(self, request, job_id):
    status_value = r.get(f"job:{job_id}:status")
    if status_value is None:
      return Response({"detail": "job not found"}, status=status.HTTP_404_NOT_FOUND)

    key = f"job:{job_id}:events"
    # On auto-reconnect the browser sends the last `id:` it saw, so we resume
    # right after it. A fresh connection replays from the start ("0").
    cursor = request.headers.get("Last-Event-ID") or "0"

    def events():
      nonlocal cursor
      # Job finished before event logging existed (or its log expired): send the stored result.
      if not r.exists(key) and status_value in ("done", "error"):
        answer = r.get(f"job:{job_id}:answer") or ""
        yield sse("message" if status_value == "done" else "error", answer)
        yield sse("done", "finished")
        return

      yield "retry: 3000\n\n"  # tells EventSource to wait 3s before reconnecting
      deadline = time.monotonic() + self.STREAM_LIMIT
      while time.monotonic() < deadline:
        # Blocks until new entries arrive after `cursor` or the timeout passes.
        result = r.xread({key: cursor}, block=self.BLOCK_MS, count=100)
        if not result:
          yield ": keep-alive\n\n"
          continue
        for entry_id, fields in result[0][1]:
          cursor = entry_id
          event = fields.get("event", "message")
          yield sse(event, fields.get("data", ""), id=entry_id)
          if event in ("done", "error"):
            return
      yield sse("error", "stream timed out")

    response = StreamingHttpResponse(events(), content_type="text/event-stream")
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"
    return response


def stream_demo(request):
  def pieces():
    try:
      for word in ["Hello","from","Mini","Denzing"]:
        for i in range(3):
          time.sleep(1)
          yield ": still cooking\n\n"
        time.sleep(1)

        yield f"event: message\ndata:{word}\n\n"
      yield "event: done\ndata:finished\n\n"
    except Exception as e:
      yield f"event: error\ndata:kitchen fire\n\n"
    finally:
      print("Table Freed!")

  response = StreamingHttpResponse(pieces(),content_type = "text/event-stream")
  response["Cache-Control"]="no-cache"
  return response

#return keeps the line one and yield generates the output one by one 

def relay_demo(request):
  def pieces():
    try:
      with httpx.stream("POST","http://127.0.0.1:8002/ask") as reply :
        reply.raise_for_status()
        for chunk in reply.iter_bytes():
          yield chunk
    except Exception as e:
      yield f"event: error\ndata:Server Error\n\n"
  return StreamingHttpResponse(pieces(),content_type = "text/event-stream") 
