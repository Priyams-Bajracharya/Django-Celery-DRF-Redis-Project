from django.urls import path
from .views import QuestionCreateView ,QuestionStatusView

urlpatterns =[
  path("",QuestionCreateView.as_view()),
  path("<str:job_id>/",QuestionStatusView.as_view()),
]