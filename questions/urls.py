from django.urls import path
from .views import QuestionCreateView ,QuestionStatusView, QuestionStreamView, relay_demo
from .views import stream_demo

urlpatterns =[
  path("",QuestionCreateView.as_view()),
  path("stream/",stream_demo),
  path("relay/",relay_demo),
  path("<str:job_id>/stream/",QuestionStreamView.as_view()),
  path("<str:job_id>/",QuestionStatusView.as_view()),
]