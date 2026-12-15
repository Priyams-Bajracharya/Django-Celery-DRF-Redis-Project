from django.db import models

# Create your models here.
class Question(models.Model):
    text = models.CharField(max_length=500)
    status = models.CharField(max_length=20, default="queued")