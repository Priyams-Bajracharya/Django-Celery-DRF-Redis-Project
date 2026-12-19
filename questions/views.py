from django.shortcuts import render

# Create your views here.
import time 
import httpx 
import uuid
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from django.http import StreamingHttpResponse

from .serializers import QuestionSerializer
from .tasks import process_question,r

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
    process_question.delay(job_id)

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
