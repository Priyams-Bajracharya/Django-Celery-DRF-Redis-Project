"""
ASGI config for config project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/asgi/
"""
#Asynchronous Server Gateway Interface(ASGI) is a specification that allows for asynchronous communication between web servers and Python web applications or frameworks. It is designed to handle long-lived connections, such as WebSockets, and can support multiple concurrent requests.

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_asgi_application()
