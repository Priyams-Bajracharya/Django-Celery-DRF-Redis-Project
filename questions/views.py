from django.shortcuts import render

# Create your views here.
import uuid
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import QuestionSerializer
from .tasks import process_question


class QuestionCreateView(APIView):
  def post(self,request):
    serializer = QuestionSerializer(data =request.data)
    serializer.is_valid(raise_exception=True)

    job_id = uuid.uuid4().hex
    process_question.delay(job_id)

    return Response({"job_id":job_id},status=status.HTTP_202_ACCEPTED)