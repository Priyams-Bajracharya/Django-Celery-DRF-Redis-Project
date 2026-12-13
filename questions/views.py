from django.shortcuts import render

# Create your views here.
import uuid
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import QuestionSerializer
from .tasks import process_question,r


class QuestionCreateView(APIView):
  def post(self,request):
    serializer = QuestionSerializer(data =request.data)
    serializer.is_valid(raise_exception=True)

    job_id = uuid.uuid4().hex
    r.set(f"job:{job_id}:question",serializer.validated_data["text"])
    r.set(f"job:{job_id}:status","queued")
    process_question.delay(job_id)

    return Response({"job_id":job_id},status=status.HTTP_202_ACCEPTED)

class QuestionStatusView(APIView):
  def get(self, request, job_id):
    status_value = r.get(f"job:{job_id}:status")
    if status_value is None:
      return Response({"detail":"Job not found"},status=404)

    progress = r.get(f"job:{job_id}:progress") or 0
    return Response({"job_id":job_id,"status":status_value,"progress":int(progress)})