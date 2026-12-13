from rest_framework import serializers 

class QuestionSerializer(serializers.Serializer):
  text= serializers.CharField(max_length=500)

  # the incoming data must have a text string value with max len of 500 , drf validates it automatically 