import os 
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

# creates a celery obj  , and its referenced by app ,
#app obj is responsible for configuring Celery , registering tasks and managing comms with the broker 
app = Celery("config")

#"read my config from Django settings, but only the lines starting with CELERY_." That's why the setting is named CELERY_BROKER_URL.
app.config_from_object(
    "django.conf:settings",
    namespace="CELERY"
)

#look inside each app for a file named tasks.py and register the tasks in it." That's how the worker finds the cook's recipes later.
app.autodiscover_tasks()