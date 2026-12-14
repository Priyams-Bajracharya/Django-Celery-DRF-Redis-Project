# Denzing Technical Onboarding – Full Reference Notes

**Purpose:** A learning and revision guide for understanding the technologies, architecture, and workflows involved in the Denzing project.

**How to use this document**
- Read the definitions to understand what each technology actually does.
- Use the analogies to remember the concepts, not as a replacement for the technical explanations.
- Follow the request flows to understand how the technologies work together.
- Treat the status labels as important:
  - **[PRACTISED]** – I have implemented or tested this in my mini project.
  - **[EXPLORED]** – I have inspected or discussed this in the company codebase.
  - **[OVERVIEW]** – I understand the basic concept but have not implemented it yet.
  - **[TO LEARN]** – Requires further study and hands-on practice.
  - **[NOT CONFIRMED]** – Possible architecture or behaviour, but not verified in the actual codebase.

---

# 1. Big Picture: Understanding the Denzing Architecture

## 1.1 What is Denzing?

Denzing is an application that combines a frontend, backend services, data systems, and AI capabilities to help users interact with institutional/business data through an AI-powered interface.

At a high level, the system contains:

1. A frontend through which users interact with the application.
2. Backend services that handle requests, authentication, business logic, and application operations.
3. AI services that process questions and execute agent workflows.
4. Data systems that store, retrieve, and process information.
5. Infrastructure that allows services and background processes to communicate and run reliably.

## 1.2 The main repositories

| Repository | Technology | Main responsibility |
|---|---|---|
| `inteliome-front-client` | Next.js / React | User interface |
| `ai-backend` | Django / DRF / Celery | Application backend and supporting services |
| `denzing-analyst` | FastAPI / Claude Agent SDK | AI analyst and agent workflows |

The repositories are separated because different parts of the application have different responsibilities.

For example:
- The frontend should focus on presenting information and handling user interactions.
- Django should handle application-level backend operations.
- FastAPI can expose the AI analyst functionality.
- AI workflows can evolve independently from the main application backend.

This separation also makes it possible to deploy, maintain, and scale services independently.

## 1.3 Confirmed request flow

From the code explored so far, one workflow is:

```text
User
  |
  v
Next.js Frontend
  |
  v
Django Backend
  |
  | HTTP POST /ask
  v
FastAPI Analyst Service
  |
  v
Claude Agent / AI Processing
  |
  v
Streaming Response (SSE)
  |
  v
Django Relays Stream
  |
  v
Frontend Displays Response
```

**Important:** The actual AI processing inside this flow depends on the implementation in `denzing-analyst`. The mini project uses a fake answer to practise the streaming mechanics.

The explored cell execution path uses Django to call FastAPI and relay the stream. Celery is not part of that particular path.

Other workflows may use background processing. Do not assume every Denzing request follows the same architecture.

## 1.4 The restaurant analogy

| Analogy | Technology | Responsibility |
|---|---|---|
| Customer | Browser / frontend | Sends requests |
| Waiter | Django backend | Handles requests |
| Specialist kitchen | FastAPI service | Handles AI-related requests |
| Order rail | RabbitMQ | Delivers background tasks |
| Cook | Celery worker | Executes background tasks |
| Whiteboard | Redis | Stores temporary data |
| Filing cabinet | Database | Stores persistent records |

The analogy is only a memory aid. The actual definitions are covered in the sections below.

---

# 2. HTTP, APIs and REST

**Status: [PRACTISED]**

## 2.1 What is HTTP?

HTTP stands for Hypertext Transfer Protocol.

It is an application-layer communication protocol used by clients and servers to exchange requests and responses.

For example:

- A browser sends an HTTP request to a backend.
- The backend processes the request.
- The backend returns an HTTP response.

An HTTP request generally contains:

- Method: what operation the client wants.
- URL: which resource or endpoint it wants to access.
- Headers: additional information, such as authentication and content type.
- Body: optional data being sent to the server.

Example:

```http
POST /api/questions/
Content-Type: application/json

{
  "text": "How many orders were placed last month?"
}
```

The backend might respond:

```json
{
  "job_id": "abc123"
}
```

## 2.2 What is an API?

API stands for Application Programming Interface.

An API is a defined interface through which one software component communicates with another.

For example, Django may expose an API endpoint that the frontend calls to submit a question.

The frontend does not need to know how Django internally processes the question. It only needs to know:
- Which endpoint to call.
- Which HTTP method to use.
- What data to send.
- What response to expect.

## 2.3 What is REST?

REST stands for Representational State Transfer.

It is an architectural style for designing network-based APIs around resources and standard HTTP operations.

Common HTTP methods:

| Method | Typical purpose | Example |
|---|---|---|
| GET | Retrieve information | Get question status |
| POST | Create or trigger something | Submit a question |
| PUT | Replace a resource | Replace user settings |
| PATCH | Partially update a resource | Change a user's name |
| DELETE | Delete a resource | Delete a saved item |

REST APIs commonly exchange JSON data.

Example:

```http
GET /api/questions/abc123/
```

Response:

```json
{
  "job_id": "abc123",
  "status": "done",
  "answer": "There were 120 orders."
}
```

## 2.4 HTTP status codes

| Code | Meaning |
|---|---|
| 200 | Request succeeded |
| 201 | Resource created |
| 202 | Request accepted; processing may continue |
| 204 | Successful request with no response body |
| 400 | Bad request |
| 401 | Authentication required or invalid |
| 403 | Authenticated but not allowed |
| 404 | Resource or endpoint not found |
| 405 | Endpoint exists, but HTTP method is not supported |
| 429 | Too many requests |
| 500 | Internal server error |
| 502 | Bad gateway |
| 503 | Service unavailable |

A 404 and 405 are different:

- 404: The requested route or resource cannot be found.
- 405: The route exists, but the method is incorrect.

## 2.5 JSON

JSON stands for JavaScript Object Notation.

It is a lightweight text-based format for representing structured data.

Example:

```json
{
  "name": "Alex",
  "age": 25,
  "active": true
}
```

JSON supports:
- Strings
- Numbers
- Booleans
- Null
- Arrays
- Objects

Python equivalent:

```python
person = {
    "name": "Alex",
    "age": 25,
    "active": True
}
```

The Python dictionary is a Python object. JSON is a serialized text representation.

Serialization converts an object into a format that can be transmitted or stored. Deserialization converts that representation back into an object.

---

# 3. Authentication and JWT

**Status: [OVERVIEW]**

## 3.1 Authentication vs authorization

**Authentication** answers: Who are you?

**Authorization** answers: What are you allowed to do?

For example:
- Logging in with valid credentials is authentication.
- Checking whether the user can access an admin page is authorization.

## 3.2 What is JWT?

JWT stands for JSON Web Token.

It is a compact token format commonly used to transmit signed claims between systems.

A JWT has three parts:

```text
header.payload.signature
```

- Header: identifies the token type and signing algorithm.
- Payload: contains claims such as user ID and expiry.
- Signature: allows the recipient to verify that the token has not been modified.

A JWT is generally signed, not encrypted.

Therefore, its payload should not contain passwords or other secrets. Anyone who obtains the token may be able to decode its payload.

## 3.3 How JWT authentication works

A typical flow:

1. User submits login credentials.
2. Backend validates the credentials.
3. Backend issues an access token.
4. Frontend sends the token with later requests.
5. Backend verifies the token and identifies the user.

Example:

```http
GET /api/profile/
Authorization: Bearer <access_token>
```

Access tokens are usually short-lived. Some systems also use refresh tokens to obtain new access tokens.

**To learn:** Inspect how authentication and permissions are implemented in the actual Denzing backend.

---

# 4. Python Fundamentals for Backend Development

**Status: [PRACTISED / TO REVISIT]**

Python is the programming language used in the backend and AI services.

Important concepts:

## 4.1 Functions

A function is a reusable block of code that performs a particular operation.

```python
def greet(name):
    return f"Hello {name}"

message = greet("Alex")
```

- `def` defines a function.
- `name` is a parameter.
- `"Alex"` is an argument.
- `return` sends a result back to the caller.

## 4.2 Objects and classes

A class defines the structure and behaviour of objects.

An object is an instance of a class.

```python
class Question:
    def __init__(self, text):
        self.text = text

    def display(self):
        return self.text

question = Question("How many orders?")
print(question.display())
```

Important terms:

- Class: blueprint for creating objects.
- Object: an instance of a class.
- `__init__`: initializer called when an instance is created.
- `self`: reference to the current instance.
- Attribute: data stored on an object.
- Method: function defined inside a class.

## 4.3 Imports and modules

A module is a Python file containing reusable code.

```python
import uuid
import httpx
```

Imports allow one file to use functionality defined in another module or library.

A package is a way of organizing related modules, usually in a directory.

## 4.4 Exceptions

Exceptions represent errors or unusual conditions that interrupt normal execution.

```python
try:
    result = 10 / 0
except ZeroDivisionError:
    print("Cannot divide by zero")
finally:
    print("This always runs")
```

- `try`: code that might fail.
- `except`: handles a matching exception.
- `finally`: executes whether an exception occurred or not.
- `raise`: explicitly raises an exception.

Use specific exception types when possible instead of catching every exception without distinction.

## 4.5 `return` vs `yield`

`return` ends a function and returns a result.

`yield` produces a value from a generator and pauses the function's execution. The function can continue when the generator is consumed again.

```python
def normal_function():
    return "Hello"

def generator_function():
    yield "Hello"
    yield "World"
```

A generator is useful when producing values progressively instead of building the entire result first.

This concept is important for streaming responses.

## 4.6 `def` vs `async def`

A normal function:

```python
def get_data():
    return "data"
```

An asynchronous function:

```python
async def get_data():
    return "data"
```

Calling an asynchronous function creates a coroutine. It normally needs to be awaited or scheduled by an event loop.

`await` allows an asynchronous function to pause while waiting for an awaitable operation.

```python
import asyncio

async def main():
    await asyncio.sleep(1)
    print("Finished")
```

Asynchronous programming is especially useful for I/O-bound work, such as waiting for HTTP requests, database operations, or external services.

It does not automatically make CPU-heavy calculations faster.

Important distinction:

- `time.sleep(2)` blocks the current thread.
- `await asyncio.sleep(2)` pauses the coroutine and allows the event loop to run other work.

---

# 5. Django and Django REST Framework

**Status: [PRACTISED / EXPLORED]**

## 5.1 What is Django?

Django is a high-level Python web framework used to build web applications and backend services.

It provides built-in functionality for:
- URL routing
- Request and response handling
- Database models and ORM
- Authentication
- Middleware
- Admin interface
- Migrations
- Security features

Django follows a model-template-view architectural pattern, commonly described through its own MTV terminology.

In API-based applications, Django views often return JSON rather than HTML.

## 5.2 What is Django REST Framework?

Django REST Framework (DRF) is a toolkit built on Django for creating REST APIs.

It provides:
- API views
- Serializers
- Authentication
- Permissions
- Validation
- Pagination
- Browsable API support

Django provides the web framework. DRF adds convenient API-building functionality.

## 5.3 Important Django components

### URL configuration

`urls.py` maps incoming URLs to views.

```python
urlpatterns = [
    path("questions/", QuestionCreateView.as_view()),
]
```

### Views

A view handles a request and produces a response.

```python
class QuestionCreateView(APIView):
    def post(self, request):
        return Response({"message": "Question received"})
```

### Serializers

A serializer converts complex data types into representations suitable for transmission, such as JSON. It can also validate incoming data and convert it into Python-native values.

```python
class QuestionSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=500)
```

Validation:

```python
serializer = QuestionSerializer(data=request.data)
serializer.is_valid(raise_exception=True)

question_text = serializer.validated_data["text"]
```

If validation fails, DRF raises a validation error and normally returns HTTP 400.

### Models

A Django model defines the structure and behaviour of data stored in a database.

```python
class Question(models.Model):
    text = models.TextField()
    status = models.CharField(max_length=20)
```

The model is not literally the database table itself; Django uses the model definition and migrations to create and manage database structures.

### Migrations

Migrations describe changes to database schema over time.

Common commands:

```bash
python manage.py makemigrations
python manage.py migrate
```

## 5.4 Django request lifecycle

A simplified flow:

```text
HTTP Request
     |
     v
Middleware
     |
     v
URL Resolver
     |
     v
View
     |
     v
Business Logic / Serializer / Model
     |
     v
HTTP Response
```

Middleware can process requests and responses globally, for example authentication, security checks, or request logging.

## 5.5 URL ordering

Django checks URL patterns in order.

The first matching pattern is selected.

Example:

```python
urlpatterns = [
    path("stream/", stream_demo),
    path("relay/", relay_demo),
    path("<str:job_id>/", QuestionStatusView.as_view()),
]
```

Specific routes should generally appear before a broad catch-all route.

Otherwise, a path such as `relay/` may be interpreted as a `job_id`.

## 5.6 DRF request example

```python
class QuestionCreateView(APIView):
    def post(self, request):
        serializer = QuestionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        question_text = serializer.validated_data["text"]

        return Response(
            {"question": question_text},
            status=200
        )
```

**Key takeaway:** Django handles incoming HTTP requests. DRF makes it easier to build APIs with validation, serialization, authentication, and response handling.

---

# 6. FastAPI

**Status: [PRACTISED / EXPLORED]**

## 6.1 What is FastAPI?

FastAPI is a Python web framework designed for building APIs.

It is built around Python type hints and supports asynchronous request handling.

Important features include:
- Automatic request validation.
- Pydantic-based data validation.
- Automatic OpenAPI documentation.
- Async endpoint support.
- ASGI compatibility.

Django and FastAPI can both build APIs. They are different frameworks with different design approaches.

A project may use Django for application-level functionality and FastAPI for a separate AI service.

## 6.2 Basic FastAPI application

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}
```

- `FastAPI()` creates the application.
- `@app.get()` registers a GET endpoint.
- `health()` handles requests to that endpoint.
- Returning a dictionary produces a JSON response.

## 6.3 Request validation with Pydantic

FastAPI commonly uses Pydantic models to validate incoming request data.

```python
from pydantic import BaseModel

class QuestionRequest(BaseModel):
    text: str
```

```python
@app.post("/ask")
async def ask(request: QuestionRequest):
    return {"question": request.text}
```

FastAPI uses the type definitions to validate incoming JSON.

## 6.4 Running FastAPI with Uvicorn

Uvicorn is an ASGI server.

It runs an ASGI-compatible Python application and handles incoming network connections.

Example:

```bash
uv run uvicorn analyst:app --reload --port 8002
```

Meaning:

- `uv run`: run inside the project's managed environment.
- `uvicorn`: start the ASGI server.
- `analyst`: Python module, usually `analyst.py`.
- `app`: application variable inside that module.
- `--reload`: restart the development server when files change.
- `--port 8002`: listen on port 8002.

## 6.5 Django vs FastAPI

| Area | Django + DRF | FastAPI |
|---|---|---|
| Main purpose | Full web framework and API development | API development |
| ORM | Built-in Django ORM | Can use external ORMs |
| Validation | DRF serializers | Pydantic |
| Routing | `urls.py` | Decorators / APIRouter |
| Async support | Supported | Designed around async support |
| Documentation | Additional tools or schema support | Automatic OpenAPI docs |
| Typical use | Main application backend | Dedicated API or AI service |

Neither framework is universally better. The appropriate choice depends on the application's requirements.

---

# 7. ASGI, WSGI and Uvicorn

**Status: [OVERVIEW]**

## 7.1 What is WSGI?

WSGI stands for Web Server Gateway Interface.

It is a standard interface between Python web applications and web servers.

It was designed primarily around synchronous request-response applications.

## 7.2 What is ASGI?

ASGI stands for Asynchronous Server Gateway Interface.

It is a standard interface between asynchronous Python applications and web servers.

It supports:
- HTTP
- WebSockets
- Asynchronous application execution

ASGI is useful for applications involving long-lived connections and asynchronous operations.

## 7.3 Where does Uvicorn fit?

Uvicorn is an ASGI server.

It receives network requests and communicates with an ASGI application.

Simplified:

```text
Browser
   |
   v
Uvicorn
   |
   v
FastAPI Application
   |
   v
Endpoint Function
```

FastAPI applications are ASGI-compatible.

Django also supports ASGI through its `asgi.py` entry point.

**To learn:** Understand Django's WSGI and ASGI deployment options and how the actual project runs in development and production.

---

# 8. Celery, RabbitMQ and Redis

**Status: [PRACTISED]**

These technologies are commonly used together for background processing.

## 8.1 Why background processing?

Some operations take a long time.

For example:
- Sending emails.
- Generating reports.
- Processing large files.
- Calling external services.
- Running AI jobs.

If the backend waits for every operation to finish before responding, the user may experience slow requests or timeouts.

Background processing allows the backend to accept work and execute it separately.

## 8.2 What is Celery?

Celery is a distributed task queue for Python.

It allows an application to send tasks to a message broker, where workers retrieve and execute them.

A task is a function registered with Celery.

Example:

```python
from celery import shared_task

@shared_task
def process_question(job_id):
    print(f"Processing {job_id}")
```

The function is now registered as a Celery task.

## 8.3 What is a message broker?

A message broker is software that receives messages from producers and delivers them to consumers.

In this architecture:
- Django is the producer.
- RabbitMQ is the broker.
- Celery workers are consumers.

The message contains information about the task to execute.

## 8.4 What is RabbitMQ?

RabbitMQ is a message broker.

It receives, routes, and delivers messages between applications and workers.

It is commonly used by Celery as a task broker.

A simplified flow:

```text
Django
  |
  | Publishes task message
  v
RabbitMQ
  |
  | Delivers message
  v
Celery Worker
  |
  v
Executes Python Task
```

RabbitMQ is not the worker. It does not execute the Python function itself.

It manages message delivery.

## 8.5 What is Redis?

Redis is an in-memory data store.

It supports data structures such as:
- Strings
- Lists
- Sets
- Hashes
- Sorted sets

It is commonly used for:
- Caching
- Temporary application state
- Job status
- Counters
- Session storage
- Message brokering in some architectures

In the mini project, Redis stores the question, job status, and final answer.

Example:

```python
r.set("job:abc123:status", "running")

status = r.get("job:abc123:status")
```

Redis can be configured for persistence, but it is often used for temporary or fast-access data.

It is not automatically a replacement for a relational database.

## 8.6 How `.delay()` works

This is one of the most important Celery concepts.

```python
process_question.delay(job_id)
```

`.delay()` is a shortcut for submitting a task asynchronously.

Conceptually:

1. Django calls `.delay()`.
2. Celery identifies the registered task.
3. Celery serializes the task name and arguments.
4. Celery publishes a message to RabbitMQ.
5. A worker receives the message.
6. The worker executes the task.

The message is conceptually similar to:

```python
{
    "task": "questions.tasks.process_question",
    "args": ["abc123"]
}
```

This is an illustration of the task information, not necessarily the exact wire format.

`.delay()` does not directly execute the task inside the Django request.

It sends the task to the broker and returns an `AsyncResult`.

## 8.7 What is a Celery worker?

A worker is a running process that consumes tasks from the broker and executes them.

Example:

```bash
uv run celery -A config worker -P solo -l info
```

Command breakdown:

| Part | Meaning |
|---|---|
| `uv run` | Run in the project environment |
| `celery` | Celery command-line interface |
| `-A config` | Locate the Celery application |
| `worker` | Start a worker |
| `-P solo` | Use the solo execution pool |
| `-l info` | Show informational logs |

A worker must be running to execute queued tasks.

A solo worker executes tasks sequentially. Multiple worker instances can consume from the same queue.

## 8.8 Celery configuration

A simplified Django Celery configuration:

```python
import os
from celery import Celery

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

app = Celery("config")

app.config_from_object(
    "django.conf:settings",
    namespace="CELERY"
)

app.autodiscover_tasks()
```

In Django settings:

```python
CELERY_BROKER_URL = "amqp://guest:guest@127.0.0.1:5673//"
```

Important concepts:

- `config_from_object()` loads configuration from Django settings.
- `namespace="CELERY"` means Celery settings use the `CELERY_` prefix.
- `autodiscover_tasks()` looks for task modules in installed Django applications.
- `CELERY_BROKER_URL` tells Celery where the broker is located.

## 8.9 Job IDs vs task IDs

These are different identifiers.

**Application job ID:** An identifier created by the application to track a user's job.

**Celery task ID:** An identifier generated by Celery to track a particular task execution.

For example:

```python
job_id = "abc123"

result = process_question.delay(job_id)

print(result.id)
```

- `abc123` is the application job ID.
- `result.id` is the Celery task ID.

## 8.10 Retries and backoff

Celery supports retrying tasks when temporary failures occur.

For example:
- An external API is temporarily unavailable.
- A network connection fails.
- A service returns a temporary error.

`max_retries` controls how many retry attempts are allowed.

Backoff controls how long the worker waits between attempts. Exponential backoff increases the waiting time progressively.

Retries should be used carefully. A permanent error will not become successful just because the task is retried.

## 8.11 Task reliability concepts to learn

- Acknowledgements: when a task is considered received or completed by the worker.
- Late acknowledgement: acknowledging after task execution, subject to configuration.
- Dead-letter queues: holding messages that cannot be processed normally.
- Idempotency: safely repeating an operation without creating unintended duplicate effects.
- Concurrency: executing multiple tasks at the same time.
- Worker failure: what happens if a worker stops during task execution.

These concepts are important for production systems.

---

# 9. Docker and Containers

**Status: [PRACTISED]**

## 9.1 What is Docker?

Docker is a platform for building, distributing, and running applications in containers.

A container packages an application or service with the environment it needs to run.

Containers help developers run services consistently across different machines.

For example, instead of manually installing RabbitMQ and Redis on a laptop, Docker can run them as containers.

## 9.2 Image vs container

**Docker image:** A packaged template used to create containers.

**Docker container:** A running or stopped instance created from an image.

A useful comparison:

- Image = class or blueprint.
- Container = running instance.

## 9.3 Running RabbitMQ and Redis

Example:

```bash
docker run -d \
  --name mini-rabbit \
  -p 5673:5672 \
  -p 15673:15672 \
  rabbitmq:3-management
```

```bash
docker run -d \
  --name mini-redis \
  -p 6378:6379 \
  redis:7
```

The port mapping follows:

```text
HOST_PORT:CONTAINER_PORT
```

For example:

```text
5673:5672
```

The laptop connects through port 5673, and Docker forwards traffic to port 5672 inside the container.

## 9.4 Common Docker commands

```bash
docker ps
```

Shows running containers.

```bash
docker ps -a
```

Shows all containers, including stopped ones.

```bash
docker logs mini-rabbit
```

Shows container logs.

```bash
docker stop mini-rabbit
```

Stops a container.

```bash
docker start mini-rabbit
```

Starts an existing container.

```bash
docker rm mini-rabbit
```

Removes a stopped container.

```bash
docker images
```

Lists images.

## 9.5 Docker Compose

Docker Compose defines and runs multi-container applications using a configuration file, commonly `compose.yml`.

It is useful when an application needs several services, such as:
- Django
- FastAPI
- RabbitMQ
- Redis
- PostgreSQL

Instead of running every container manually, Compose can manage them together.

**To learn:** Understand services, networks, volumes, environment variables, health checks, and dependencies in the actual project Compose files.

---

# 10. Streaming: Polling, SSE and WebSockets

**Status: [PRACTISED]**

Different communication patterns solve different problems.

## 10.1 Polling

Polling means the client repeatedly sends requests to check whether something has changed.

Example:

```text
Client: Is the job finished?
Server: No.

Client: Is the job finished?
Server: No.

Client: Is the job finished?
Server: Yes.
```

Advantages:
- Simple to implement.
- Works with ordinary HTTP endpoints.

Disadvantages:
- Repeated requests.
- Can create unnecessary server load.
- Updates are only discovered when the next poll happens.

## 10.2 Server-Sent Events (SSE)

SSE is a mechanism that allows a server to send a stream of events to a client over an HTTP connection.

It is one-way communication:

```text
Server ---> Client
```

The server can send multiple events over one open connection.

SSE is useful when the server needs to progressively send updates, such as AI-generated text.

## 10.3 WebSockets

WebSockets provide a persistent, bidirectional communication channel.

Both sides can send messages:

```text
Client <----> Server
```

Useful for:
- Chat applications.
- Live collaboration.
- Multiplayer applications.
- Real-time dashboards.

## 10.4 Comparison

| Feature | Polling | SSE | WebSockets |
|---|---|---|---|
| Communication | Repeated HTTP requests | Server to client | Two-way |
| Persistent connection | No | Yes | Yes |
| Real-time updates | Depends on polling interval | Yes | Yes |
| Complexity | Low | Moderate | Higher |
| Common use | Job status | AI output stream | Interactive chat |

## 10.5 SSE message format

An SSE stream contains text events separated by blank lines.

Example:

```text
event: message
data:Hello

event: message
data:World

event: done
data:finished

```

Important fields:

- `event:` identifies the event type.
- `data:` contains the event data.
- A blank line terminates an event.

A comment line begins with `:` and can be used as a heartbeat.

Example:

```text
: keep-alive

```

A heartbeat can help keep a connection alive through intermediaries that might otherwise close an idle connection.

## 10.6 Why does a stream sometimes show HTTP 200 even when it fails?

Once an HTTP streaming response begins, the server has already sent its HTTP status and headers.

If the stream fails after the response starts, the server generally cannot replace the original HTTP status with a 500 response.

Therefore, applications should communicate stream-level success and failure through events such as:

```text
event: error
data:Something went wrong

```

A successful stream can end with:

```text
event: done
data:finished

```

A 200 response only means the HTTP request was accepted successfully at the HTTP level. It does not necessarily mean the entire streamed operation completed successfully.

---

# 11. Streaming in Django

**Status: [PRACTISED]**

Django provides `StreamingHttpResponse` for returning response content progressively.

Example:

```python
import time
from django.http import StreamingHttpResponse

def stream_demo(request):

    def pieces():
        for word in ["Hello", "from", "Mini", "Denzing"]:
            time.sleep(1)
            yield f"event: message\ndata:{word}\n\n"

        yield "event: done\ndata:finished\n\n"

    return StreamingHttpResponse(
        pieces(),
        content_type="text/event-stream"
    )
```

What happens:

1. The view creates a generator.
2. `StreamingHttpResponse` consumes the generator.
3. Each yielded chunk becomes part of the HTTP response.
4. The client receives the content progressively.

Important distinction:

- `return` hands the response object to Django.
- `yield` produces the next piece of response content.
- The response machinery handles sending the content over the network.

`yield` itself does not directly send data to the browser.

---

# 12. HTTPX: Python HTTP Client

**Status: [PRACTISED]**

## 12.1 What is HTTPX?

HTTPX is a Python HTTP client library.

It allows Python applications to send HTTP requests to other services.

For example, Django can use HTTPX to call FastAPI.

## 12.2 Basic request

```python
import httpx

response = httpx.get("http://127.0.0.1:8002/health")

print(response.status_code)
print(response.json())
```

## 12.3 Streaming requests

A normal request commonly reads the response body before returning the response object.

A streaming request allows the application to consume the response progressively.

```python
with httpx.stream(
    "POST",
    "http://127.0.0.1:8002/ask"
) as reply:

    reply.raise_for_status()

    for chunk in reply.iter_text():
        print(chunk)
```

Important HTTPX methods:

| Method | Meaning |
|---|---|
| `httpx.get()` | Send GET request |
| `httpx.post()` | Send POST request |
| `httpx.stream()` | Open a streaming response |
| `reply.raise_for_status()` | Raise an exception for HTTP error status codes |
| `reply.iter_text()` | Iterate over response text chunks |
| `reply.iter_bytes()` | Iterate over response byte chunks |
| `reply.iter_lines()` | Iterate over response lines |

These are HTTPX methods, not built-in Python string methods.

## 12.4 `raise_for_status()`

A server can respond with HTTP 404 or 500 without the HTTP client automatically treating the response as a Python exception.

Calling:

```python
reply.raise_for_status()
```

causes HTTPX to raise an exception for an unsuccessful HTTP status.

This allows normal exception handling:

```python
try:
    reply = httpx.get("http://127.0.0.1:8002/health")
    reply.raise_for_status()

except httpx.HTTPStatusError as e:
    print("The server returned an error:", e)
```

---

# 13. Django Relaying a FastAPI Stream

**Status: [PRACTISED]**

This is an important service-to-service communication pattern.

Suppose the frontend calls Django, but the AI response is generated by FastAPI.

Django can call FastAPI and relay the response chunks to the frontend.

```python
import httpx
from django.http import StreamingHttpResponse

def relay_demo(request):

    def pieces():
        try:
            with httpx.stream(
                "POST",
                "http://127.0.0.1:8002/ask"
            ) as reply:

                reply.raise_for_status()

                for chunk in reply.iter_bytes():
                    yield chunk

        except Exception:
            yield b"event: error\ndata:Server Error\n\n"

    return StreamingHttpResponse(
        pieces(),
        content_type="text/event-stream"
    )
```

Flow:

```text
Frontend
   |
   | GET /relay/
   v
Django
   |
   | POST /ask
   v
FastAPI
   |
   | Stream chunks
   v
Django
   |
   | Yield chunks
   v
Frontend
```

Django is acting as a relay or intermediary.

The frontend does not need to call the FastAPI service directly.

Important details:
- Both services must be running.
- The FastAPI URL must be reachable from the Django process.
- `httpx.stream()` opens a streaming response.
- `iter_bytes()` yields bytes.
- `yield` forwards each chunk to Django's streaming response.
- `raise_for_status()` ensures HTTP errors are handled.

**Production consideration:** A real relay should handle connection cleanup, cancellation, logging, timeouts, and error reporting carefully.

---

# 14. Celery Calling FastAPI in the Background

**Status: [PRACTISED]**

This is different from Django relaying a stream directly to a user.

In this workflow, the user does not need to stay connected while the AI service processes the request.

Example:

```python
import httpx
from celery import shared_task

@shared_task
def ask_analyst(job_id):

    try:
        with httpx.stream(
            "POST",
            "http://127.0.0.1:8002/ask"
        ) as reply:

            reply.raise_for_status()

            event = ""
            words = []

            for line in reply.iter_lines():

                if line.startswith("event:"):
                    event = line.removeprefix("event:").strip()

                elif line.startswith("data:") and event == "message":
                    words.append(
                        line.removeprefix("data:").strip()
                    )

        r.set(
            f"job:{job_id}:answer",
            " ".join(words)
        )

        r.set(
            f"job:{job_id}:status",
            "done"
        )

    except Exception as e:
        r.set(f"job:{job_id}:status", "error")
        r.set(f"job:{job_id}:answer", str(e))
```

The task:
1. Calls FastAPI.
2. Receives the SSE stream.
3. Reads it line by line.
4. Collects message data.
5. Stores the final answer in Redis.
6. Updates the job status.

The example is intentionally simplified. A production parser should correctly handle blank lines, event boundaries, multiple data lines, timeouts, and unexpected stream termination.

## 14.1 Why use `iter_lines()` here?

The task needs to inspect the SSE structure.

For example:

```text
event: message
data:fake

event: message
data:AI

event: done
data:finished

```

The code tracks the event name.

It only collects data from `message` events.

The resulting list becomes:

```python
["fake", "AI"]
```

With the third message included:

```python
["fake", "AI", "answer"]
```

Joining the list:

```python
" ".join(words)
```

Produces:

```text
fake AI answer
```

The `done` event is not included in the answer.

## 14.2 Comparing the two approaches

| Django relay | Celery background task |
|---|---|
| User is waiting | User may leave |
| Forwards chunks progressively | Collects the result |
| Uses `StreamingHttpResponse` | Uses a background worker |
| Can show live output | Can return a result later |
| Browser connection matters | Job can outlive browser connection |

These are two different patterns, not interchangeable implementations of the same thing.

---

# 15. Redis Job Tracking and Background Job Lifecycle

**Status: [PRACTISED]**

A background task often needs a way for the frontend to discover its progress.

A simple lifecycle:

```text
QUEUED
  |
  v
RUNNING
  |
  +------> DONE
  |
  +------> FAILED
```

Example Redis keys:

```text
job:abc123:question
job:abc123:status
job:abc123:answer
```

A Django endpoint can return:

```json
{
  "job_id": "abc123",
  "status": "running"
}
```

The frontend can poll this endpoint until the status becomes `done` or `failed`.

## 15.1 Why store status separately?

The task execution and the user's request are separate operations.

The application needs a way to track:
- Whether the task has been queued.
- Whether a worker has started it.
- Whether it has completed.
- Whether it failed.
- What result it produced.

## 15.2 Redis TTL

TTL means Time To Live.

Redis can automatically expire a key after a configured duration.

Example:

```python
r.setex("job:abc123:status", 3600, "done")
```

The key expires after 3600 seconds.

This prevents temporary job data from accumulating forever.

**To learn:** Redis TTL, atomic operations, locks, job-state consistency, and when persistent job information should be stored in a database instead.

---

# 16. Frontend: React and Next.js

**Status: [OVERVIEW / TO LEARN]**

The frontend is the part of the application users interact with.

The main frontend technologies in the Denzing stack include React, Next.js, TanStack Query, Tailwind CSS, Jotai, and shadcn/ui.

## 16.1 What is React?

React is a JavaScript library for building user interfaces.

It allows developers to create reusable UI components.

A component is a reusable piece of interface.

Example:

```jsx
function Welcome() {
    return <h1>Hello!</h1>;
}
```

A React application is composed of components.

Examples:
- Navigation bar
- Sidebar
- Chat window
- Question input
- Message bubble
- Dashboard card

## 16.2 JSX

JSX is a syntax extension used with React.

It allows developers to write markup-like syntax inside JavaScript.

```jsx
const element = <h1>Hello World</h1>;
```

JSX is transformed into JavaScript that React can use to create UI elements.

## 16.3 Props and state

**Props** are values passed from a parent component to a child component.

**State** is data managed by a component that can change over time.

Example:

```jsx
function Greeting({ name }) {
    return <h1>Hello {name}</h1>;
}
```

Here, `name` is a prop.

A simple state example:

```jsx
import { useState } from "react";

function Counter() {
    const [count, setCount] = useState(0);

    return (
        <button onClick={() => setCount(count + 1)}>
            {count}
        </button>
    );
}
```

When state changes, React updates the relevant UI.

## 16.4 What is Next.js?

Next.js is a React framework.

It adds application-level capabilities such as:
- Routing
- Server-side rendering
- Static generation
- Server components
- API and server functionality
- Build and deployment tooling

React is the UI library. Next.js provides a framework around React applications.

A Next.js project can organize pages and layouts using its routing system.

## 16.5 Client-side vs server-side rendering

**Client-side rendering (CSR):** The browser runs JavaScript to render and update the interface.

**Server-side rendering (SSR):** The server generates HTML for a request and sends it to the browser.

**Static generation:** Pages are generated ahead of time and served as static output.

Different rendering strategies can be used depending on the page and application requirements.

## 16.6 TanStack Query

TanStack Query is a library for managing server state in frontend applications.

Server state means data that lives outside the frontend, usually on a backend or API.

It helps with:
- Fetching data.
- Caching responses.
- Refetching data.
- Tracking loading and error states.
- Mutations.
- Cache invalidation.

Example:

```jsx
const { data, isLoading, error } = useQuery({
    queryKey: ["questions"],
    queryFn: fetchQuestions
});
```

The query key identifies the data in the query cache.

TanStack Query is not the same as a general-purpose global state library. It specializes in data coming from external sources.

## 16.7 Jotai

Jotai is a state management library for React.

It uses small units of state called atoms.

Example:

```jsx
import { atom, useAtom } from "jotai";

const countAtom = atom(0);

function Counter() {
    const [count, setCount] = useAtom(countAtom);

    return (
        <button onClick={() => setCount(count + 1)}>
            {count}
        </button>
    );
}
```

Jotai can be used for client-side application state shared across components.

For example:
- Selected workspace.
- Current sidebar state.
- UI preferences.
- Temporary interaction state.

## 16.8 TanStack Query vs Jotai

| TanStack Query | Jotai |
|---|---|
| Server state | Client state |
| Fetches and caches API data | Manages application state |
| Handles loading and errors | Manages atoms and derived state |
| Refetching and cache invalidation | Shared state across components |

They solve different problems and can be used together.

## 16.9 Tailwind CSS

Tailwind CSS is a utility-first CSS framework.

Instead of writing a separate CSS class for every style, developers apply utility classes directly in markup.

Example:

```jsx
<div className="flex items-center gap-4 p-4">
    Hello
</div>
```

Examples:
- `flex`: display flex.
- `items-center`: align items along the cross axis.
- `gap-4`: spacing between children.
- `p-4`: padding.

Tailwind helps create consistent UI styling without writing large amounts of custom CSS.

## 16.10 shadcn/ui

shadcn/ui is a collection of reusable UI components and implementation patterns built around tools such as Radix UI and Tailwind CSS.

It provides components such as:
- Buttons
- Dialogs
- Dropdowns
- Inputs
- Tables
- Tooltips

Unlike a traditional component library that is only installed as a dependency, shadcn/ui commonly adds component source code directly to the project so developers can customize it.

## 16.11 pnpm

pnpm is a JavaScript package manager.

It installs and manages project dependencies.

Common commands:

```bash
pnpm install
pnpm dev
pnpm build
pnpm lint
```

- `pnpm install`: install dependencies.
- `pnpm dev`: run the development script.
- `pnpm build`: build the application.
- `pnpm lint`: run linting if configured.

**To learn:** Inspect the actual frontend package scripts and identify where components, routes, API calls, hooks, and state management are implemented.

---

# 17. AI Agents and Claude Agent SDK

**Status: [OVERVIEW / TO LEARN]**

## 17.1 What is an AI model?

An AI model is a system trained to identify patterns and generate outputs based on its input.

A language model processes text and generates text or structured outputs.

A basic language model interaction:

```text
User question
     |
     v
Language model
     |
     v
Generated answer
```

A normal model response does not necessarily mean the system has executed external actions or retrieved live information.

## 17.2 What is an AI agent?

An AI agent is a system that uses a model to decide what actions to take toward a goal.

An agent can:
1. Receive a task.
2. Understand the request.
3. Decide whether it needs a tool.
4. Call a tool.
5. Inspect the tool result.
6. Decide what to do next.
7. Return a final answer.

An agent may perform multiple steps rather than generating one response immediately.

## 17.3 Agent loop

A simplified agent loop:

```text
User Request
     |
     v
Model reasons about request
     |
     v
Does it need a tool?
     |
  Yes|             No
     v              |
Tool execution      |
     |              |
     v              |
Tool result         |
     |              |
     +----> Model <-+
              |
              v
         Final answer
```

The loop continues until the model decides it has completed the task or reaches a stopping condition.

## 17.4 What is a tool?

A tool is a function or capability that an agent can invoke to perform an operation.

Examples:
- Search a database.
- Execute a SQL query.
- Read a file.
- Search a knowledge base.
- Call an external API.

A tool gives the agent a way to interact with systems beyond simply generating text.

## 17.5 Claude Agent SDK

The Claude Agent SDK provides a way to build agent applications using Claude's agent capabilities.

It supports agent execution, tool usage, permissions, and related functionality.

A simplified conceptual example:

```python
from claude_agent_sdk import query

async for message in query(
    prompt="Explain the latest enrollment trends."
):
    print(message)
```

The actual API, options, message types, and tool configuration depend on the SDK version and project implementation.

Concepts to understand:
- `query()`: starts an agent interaction.
- `ClaudeAgentOptions`: configures agent behaviour.
- `AssistantMessage`: represents assistant output.
- `ResultMessage`: represents result information.
- Tools: capabilities the agent can use.
- Permission modes: control what the agent is allowed to do.

## 17.6 Tools vs allowed tools

These are different concepts.

- Available tools: capabilities that exist in the agent environment.
- Allowed tools: tools the agent is permitted to use under the configured permissions.

Tool availability and permission are important security boundaries.

## 17.7 Prompt vs hook

A prompt is an instruction provided to the model.

A hook is application code executed at a defined point in the agent lifecycle.

A prompt influences model behaviour. A hook can enforce application-level logic, such as checking or blocking an operation.

Do not rely on prompt wording alone for critical security controls.

## 17.8 Guardrails

Guardrails are controls that constrain system behaviour and reduce unsafe or invalid operations.

Examples:
- Restricting which database tables an agent can query.
- Preventing access to unauthorized information.
- Validating SQL before execution.
- Limiting result sizes.
- Blocking unsafe tool calls.
- Redacting sensitive information.

Guardrails should be enforced in application code and infrastructure where appropriate, not only through natural-language instructions.

## 17.9 PII

PII stands for Personally Identifiable Information.

It refers to information that can identify a person, directly or indirectly.

Examples:
- Full name.
- Email address.
- Phone number.
- Government identification number.
- Certain combinations of personal information.

AI applications need to consider how PII is collected, processed, logged, stored, and exposed.

Important topics:
- Data minimization.
- Redaction.
- Access controls.
- Logging policies.
- Retention.
- Secure transmission.

**To learn:** Study the actual Denzing PII requirements and where the code enforces them.

---

# 18. MCP – Model Context Protocol

**Status: [OVERVIEW / TO LEARN]**

## 18.1 What is MCP?

MCP stands for Model Context Protocol.

It is a protocol that standardizes how AI applications connect to external tools and context providers.

It allows an AI application to interact with MCP servers that expose capabilities.

An MCP server can expose:
- Tools.
- Resources.
- Prompts.

## 18.2 How MCP works

A simplified architecture:

```text
AI Application / Agent
        |
        | MCP connection
        v
     MCP Client
        |
        v
     MCP Server
        |
        +---- Tool
        |
        +---- Resource
        |
        +---- Prompt
        |
        v
External System
```

For example, an MCP server could expose a tool that queries a database.

The agent can discover and invoke that tool through the MCP connection.

## 18.3 MCP vs normal function calling

A normal Python function can be called directly inside an application.

MCP defines a standardized way for separate systems to expose and consume capabilities.

This makes it easier to reuse tools across compatible AI applications.

## 18.4 Important MCP concepts

- MCP client: connects to an MCP server.
- MCP server: exposes capabilities.
- Tool: an executable operation.
- Resource: information that can be provided to the client.
- Prompt: a reusable prompt template.
- Transport: the communication mechanism used between client and server.

**To learn:**
- Create a simple MCP server.
- Register a custom tool.
- Connect an agent to the server.
- Understand tool schemas and results.
- Explore `create_sdk_mcp_server` and the relevant Claude SDK APIs.
- Understand how Denzing uses MCP in its real architecture.

---

# 19. Embeddings and RAG

**Status: [OVERVIEW / TO LEARN]**

## 19.1 What are embeddings?

An embedding is a numerical representation of data, often text, in a vector space.

The goal is to represent semantic meaning in a form that can be compared mathematically.

Texts with similar meanings may have vectors that are close to one another.

Example:

```text
"How many students enrolled?"
"Student enrollment numbers"
```

These sentences use different words but have related meanings.

An embedding model converts each text into a vector.

## 19.2 Vector similarity

A vector database or search system can compare embeddings to find semantically similar content.

Common similarity measures include:
- Cosine similarity.
- Dot product.
- Euclidean distance.

The selected method depends on the embedding model and retrieval system.

## 19.3 What is RAG?

RAG stands for Retrieval-Augmented Generation.

It is a pattern where relevant information is retrieved from an external knowledge source and provided to a language model as context.

A typical flow:

```text
User Question
     |
     v
Create Query Embedding
     |
     v
Search Knowledge Base
     |
     v
Retrieve Relevant Documents
     |
     v
Build Prompt With Context
     |
     v
Language Model
     |
     v
Generated Answer
```

RAG helps a model answer questions using information from a specific knowledge base.

It does not automatically guarantee correctness. Retrieval quality and source quality matter.

## 19.4 RAG vs fine-tuning

**RAG:** Retrieves external information at request time and provides it to the model.

**Fine-tuning:** Updates model behaviour through additional training.

RAG is often useful when information changes frequently or needs to be traceable to source documents.

Fine-tuning is more appropriate for changing model behaviour, style, or task performance in ways supported by the training approach.

## 19.5 Important RAG concepts to learn

- Document ingestion.
- Text extraction.
- Chunking.
- Embedding generation.
- Vector storage.
- Similarity search.
- Metadata filtering.
- Reranking.
- Context construction.
- Source citations.
- Retrieval evaluation.

**To learn:** Trace one real Denzing question through document retrieval, context construction, and answer generation.

---

# 20. Langfuse and Observability

**Status: [OVERVIEW / TO LEARN]**

## 20.1 What is observability?

Observability is the ability to understand a system's internal behaviour by examining the information it produces.

Common observability signals:
- Logs.
- Metrics.
- Traces.

These help developers understand what happened when a request was processed.

## 20.2 What is Langfuse?

Langfuse is an observability and evaluation platform for LLM applications.

It helps developers inspect and analyze AI interactions.

It can help track:
- Model calls.
- Prompts.
- Input and output.
- Latency.
- Token usage.
- Tool calls.
- Errors.
- Traces.

## 20.3 What is a trace?

A trace represents the execution of an operation or request.

For an AI agent, a trace might contain:

```text
User Request
    |
    +---- Agent invocation
    |
    +---- Model call
    |
    +---- Tool call
    |
    +---- Tool result
    |
    +---- Second model call
    |
    +---- Final answer
```

A trace helps identify which step failed or consumed the most time.

## 20.4 Logs vs metrics vs traces

| Type | What it tells us | Example |
|---|---|---|
| Logs | What happened | API returned an error |
| Metrics | How much / how often | Request latency |
| Traces | How a request travelled through components | Django → FastAPI → model → tool |

**To learn:** Inspect a complete Denzing Langfuse trace and understand how a request maps to individual model and tool operations.

---

# 21. Databases and SQL

**Status: [OVERVIEW / TO REVISIT]**

## 21.1 What is a database?

A database is an organized system for storing, managing, and retrieving information.

Applications use databases to preserve data beyond the lifetime of an individual request or process.

For example:
- User accounts.
- Questions.
- Conversations.
- Business records.
- Job history.

## 21.2 Relational databases

A relational database stores data in tables containing rows and columns.

Example:

| id | name | department |
|---|---|---|
| 1 | Alex | Sales |
| 2 | Sam | Finance |

Tables can be related using keys.

## 21.3 Primary keys and foreign keys

**Primary key:** A column or combination of columns that uniquely identifies a row.

**Foreign key:** A column that references a key in another table.

Example:

```text
students
--------
student_id (PK)
name

enrollments
-----------
enrollment_id (PK)
student_id (FK)
term_id
```

## 21.4 SQL

SQL stands for Structured Query Language.

It is used to define, query, and manipulate relational database data.

Example:

```sql
SELECT department, COUNT(*) AS employee_count
FROM employees
GROUP BY department;
```

## 21.5 ORM

ORM stands for Object-Relational Mapping.

It allows developers to interact with relational database records using programming-language objects rather than writing every SQL statement manually.

Django includes an ORM.

Example:

```python
Question.objects.filter(status="done")
```

The ORM translates this operation into a database query.

Understanding SQL remains important because ORM queries can still produce inefficient or incorrect database operations.

## 21.6 Application database vs analytical warehouse

An application database is generally designed to support operational application workflows.

An analytical warehouse is designed to support reporting, analytics, and large-scale data analysis.

Denzing also involves data warehouse concepts and BigQuery/Dataform workflows.

These are different concerns from the small Redis job-tracking example in the mini project.

**To learn:** Revisit SQL joins, aggregations, CTEs, window functions, query performance, BigQuery, and the Denzing data model.

---

# 22. Git and GitHub

**Status: [PRACTISED]**

## 22.1 What is Git?

Git is a distributed version control system.

It tracks changes to files over time and allows developers to collaborate on code.

## 22.2 What is GitHub?

GitHub is a platform for hosting Git repositories and collaborating through pull requests, issues, code reviews, and other features.

Git is the version control tool. GitHub is one platform built around Git.

## 22.3 Basic Git workflow

```bash
git status
git add .
git commit -m "Add question endpoint"
git push
```

- `git status`: inspect working-tree changes.
- `git add`: stage selected changes.
- `git commit`: save a local snapshot.
- `git push`: upload commits to a remote repository.

## 22.4 Branches

A branch is an independent line of development.

Branches allow developers to work on features without directly changing the main development branch.

A typical workflow:

```text
main
 |
 +---- feature/question-endpoint
 |
 +---- bugfix/stream-error
```

A pull request allows changes to be reviewed before merging.

**To learn:** Branching strategy, merge conflicts, rebasing, pull requests, code reviews, and the team's Git conventions.

---

# 23. Development Environment and Project Tooling

## 23.1 uv

**Status: [PRACTISED]**

`uv` is a Python package and project management tool.

It can manage:
- Python environments.
- Python versions.
- Dependencies.
- Lockfiles.
- Running project commands.

Common commands:

```bash
uv sync
uv add httpx
uv run python manage.py runserver
uv run pytest
```

## 23.2 Virtual environments

A virtual environment isolates Python dependencies for a project.

This helps prevent dependency conflicts between projects.

For example, one project might need one version of Django while another project needs a different version.

## 23.3 Environment variables

Environment variables provide configuration to applications without hardcoding values into source code.

Examples:
- Database URL.
- API keys.
- Secret keys.
- Redis URL.
- RabbitMQ URL.

Sensitive values should not be committed to Git.

## 23.4 Configuration files

Common project configuration files:

| File | Purpose |
|---|---|
| `pyproject.toml` | Python project configuration and dependencies |
| `uv.lock` | Locked Python dependency versions |
| `package.json` | JavaScript project configuration and dependencies |
| `pnpm-lock.yaml` | Locked JavaScript dependency versions |
| `Dockerfile` | Instructions for building a Docker image |
| `compose.yml` | Configuration for multiple containers |
| `.env` | Environment-specific configuration |
| `.gitignore` | Files Git should ignore |

---

# 24. Mini Denzing Practice Project

**Status: [PRACTISED]**

The mini project was created to understand how backend components communicate.

It is a learning project, not a copy of the production Denzing application.

## 24.1 Components

| Component | Port | Purpose |
|---|---:|---|
| Django | 8001 | API backend |
| FastAPI | 8002 | Fake AI analyst |
| RabbitMQ | Host 5673 | Celery broker |
| RabbitMQ dashboard | Host 15673 | Management interface |
| Redis | Host 6378 | Temporary job storage |

## 24.2 Slice 1: Background task

Implemented:
- Django endpoint to receive a question.
- DRF serializer to validate the question.
- Application job ID generation.
- Redis storage.
- Celery task.
- RabbitMQ broker.
- Celery worker.
- Job status tracking.

Flow:

```text
POST Question
     |
     v
Django
     |
     +---- Save question in Redis
     |
     +---- Set status = queued
     |
     +---- process_question.delay(job_id)
                    |
                    v
                RabbitMQ
                    |
                    v
               Celery Worker
                    |
                    v
              Process Question
                    |
                    v
               Update Redis
```

## 24.3 Slice 2: FastAPI streaming

Implemented:
- FastAPI endpoint `/ask`.
- `StreamingResponse`.
- Async generator.
- SSE messages.
- Django relay using HTTPX.
- Celery task calling FastAPI.
- SSE parsing and Redis storage.

### FastAPI endpoint

```python
@app.post("/ask")
async def ask():

    async def pieces():
        for word in ["fake", "AI", "answer"]:
            await asyncio.sleep(1)
            yield f"event: message\ndata:{word}\n\n"

        yield "event: done\ndata:finished\n\n"

    return StreamingResponse(
        pieces(),
        media_type="text/event-stream"
    )
```

### Testing with curl

```powershell
curl.exe -N -X POST http://127.0.0.1:8002/ask
```

Command breakdown:

- `curl.exe`: HTTP client.
- `-N`: disables curl's output buffering.
- `-X POST`: sends a POST request.
- `127.0.0.1`: localhost.
- `8002`: FastAPI port.
- `/ask`: endpoint.

`curl` is useful for testing an API without building a frontend.

### Testing the Django relay

```powershell
curl.exe -N http://127.0.0.1:8001/api/questions/relay/
```

This contacts Django. Django then calls FastAPI internally.

### Testing the Celery task

Start a worker:

```bash
uv run celery -A config worker -P solo -l info
```

Open Django shell:

```bash
uv run python manage.py shell
```

Submit the task:

```python
from questions.tasks import ask_analyst

result = ask_analyst.delay("test1")

print(result.id)
```

Inspect Redis:

```python
from questions.tasks import r

r.get("job:test1:answer")
```

This confirms that:
1. Celery received the task.
2. RabbitMQ delivered it to the worker.
3. The worker called FastAPI.
4. FastAPI returned an SSE stream.
5. The worker collected the answer.
6. Redis stored the result.

---

# 25. Troubleshooting Reference

| Problem | Possible cause | What to check |
|---|---|---|
| Django cannot start | Port already in use | Check running processes |
| FastAPI connection refused | FastAPI is not running | Check Uvicorn terminal |
| HTTP 404 | Incorrect URL | Check route and prefix |
| HTTP 405 | Wrong HTTP method | Check GET vs POST |
| Celery task stays queued | Worker not running or broker issue | Check worker and RabbitMQ |
| Worker cannot connect | Incorrect broker URL or RabbitMQ unavailable | Check port and credentials |
| Redis returns `None` | Key missing, expired, or not written | Check key name and task execution |
| Task fails immediately | Python exception or dependency problem | Inspect worker traceback |
| Stream appears all at once | Buffering or incorrect streaming path | Check `-N`, generator, and response handling |
| Updated task code does not run | Worker still has old code loaded | Restart worker |
| Frontend cannot call backend | URL, port, CORS, or network issue | Inspect browser network tab and backend logs |

Useful debugging commands:

```bash
docker ps
docker logs mini-rabbit
docker logs mini-redis
```

```bash
curl.exe -N http://127.0.0.1:8001/api/questions/relay/
```

Check the logs of each service separately:
- Django terminal.
- FastAPI/Uvicorn terminal.
- Celery worker terminal.
- Docker container logs.

---

# 26. Production Concepts Still to Learn

These topics matter when moving from a working demonstration to a reliable application.

## Backend and task processing

- Idempotency.
- Task retries and retry policies.
- Worker crashes and task recovery.
- Acknowledgements.
- Dead-letter queues.
- Task concurrency.
- Database transactions.
- Distributed locks.
- Timeouts.
- Graceful shutdown.
- Rate limiting.
- Connection pooling.

## Streaming

- SSE reconnection behaviour.
- Heartbeats.
- Client disconnection.
- Cancellation.
- Stream error handling.
- Proxy buffering.
- Backpressure.
- Async streaming and blocking operations.

## Redis and databases

- Redis TTL.
- Redis atomic operations.
- Redis locks.
- Persistent database job tracking.
- Database indexes.
- Query optimization.
- Transactions.
- Connection management.

## AI agents

- Claude Agent SDK in depth.
- Tool creation.
- MCP server creation.
- Agent sessions.
- Permissions.
- Guardrails.
- PII handling.
- Subagents.
- Context management.
- RAG pipeline.
- Agent evaluation.
- Prompt management.

## Observability

- Structured logging.
- Metrics.
- Distributed tracing.
- Langfuse.
- Token usage.
- Latency analysis.
- Error tracking.

## Frontend

- React component lifecycle.
- Hooks.
- Next.js routing.
- Server and client components.
- TanStack Query.
- Jotai.
- Tailwind CSS.
- shadcn/ui.
- API integration.
- SSE consumption in the browser.
- Error and loading states.

---

# 27. How to Approach a New Denzing Ticket

The goal of learning these technologies is to become capable of understanding and implementing real tasks.

When assigned a ticket:

## Step 1: Understand the requirement

Ask:
- What behaviour needs to change?
- What is the expected result?
- Which user or business workflow is affected?
- Is this a bug or a new feature?

## Step 2: Trace the existing flow

Identify:
- Frontend component.
- API endpoint.
- Backend view or route.
- Service or task.
- Database or external dependency.
- Response returned to the frontend.

## Step 3: Find the relevant code

Use:
- Search.
- Imports.
- URL routing.
- Function calls.
- Existing tests.
- Git history.

Avoid changing files before understanding how they connect.

## Step 4: Understand the existing pattern

Look for similar implementations.

Questions:
- Is there already a similar endpoint?
- How are errors handled?
- How is authentication applied?
- How are responses structured?
- Are background tasks involved?
- Are there existing tests?

## Step 5: Implement incrementally

A good workflow:

1. Make the smallest relevant change.
2. Run the relevant tests.
3. Test the endpoint or UI.
4. Inspect logs.
5. Check edge cases.
6. Review the diff.
7. Commit the change according to team conventions.

## Step 6: Communicate blockers

A blocker is something preventing progress, such as:
- Missing permissions.
- An unavailable service.
- Unclear requirements.
- Missing data.
- A failing dependency.
- An environment problem.

When blocked, explain:
1. What you were trying to do.
2. What you expected.
3. What actually happened.
4. What you already checked.
5. What help or clarification you need.

---

# 28. Learning Progress Tracker

Update these as we cover more of the stack.

| Technology / Concept | Current status |
|---|---|
| Python fundamentals | Practised; revisit OOP and async |
| HTTP and REST | Practised |
| JSON | Practised |
| JWT | Basic overview |
| Django | Practised |
| Django REST Framework | Practised |
| FastAPI | Practised |
| ASGI / WSGI | Basic overview |
| Uvicorn | Practised |
| Celery | Practised |
| RabbitMQ | Practised |
| Redis | Practised |
| Docker | Practised |
| Docker Compose | To learn further |
| HTTPX | Practised |
| SSE | Practised |
| WebSockets | Basic overview |
| Polling | Practised |
| React | To learn |
| Next.js | To learn |
| TanStack Query | To learn |
| Jotai | To learn |
| Tailwind CSS | To learn |
| shadcn/ui | To learn |
| pnpm | Basic exposure |
| Claude Agent SDK | To learn further |
| AI agent loop | Basic overview |
| MCP | Basic overview |
| Guardrails | Basic overview |
| PII handling | To learn |
| Embeddings | Basic overview |
| RAG | Basic overview |
| Langfuse | To learn |
| SQL and databases | Revisit and deepen |
| Git and GitHub | Practised |
| Production reliability | To learn |

---

# 29. Self-Assessment Questions

Try answering these without looking at the explanations.

## Backend fundamentals

1. What happens when a browser sends an HTTP request to Django?
2. What is the difference between Django and Django REST Framework?
3. What is a serializer responsible for?
4. What is the difference between a Python dictionary and JSON?
5. What is the difference between authentication and authorization?
6. What is the difference between `return` and `yield`?

## Background processing

7. Why do we use Celery?
8. What does `.delay()` actually do?
9. What is the difference between RabbitMQ and Redis?
10. What does a Celery worker do?
11. What is the difference between an application job ID and a Celery task ID?
12. Why might a task need retries?
13. What is idempotency?

## Services and streaming

14. Why might an application use both Django and FastAPI?
15. What is Uvicorn responsible for?
16. What is ASGI?
17. What is the difference between polling, SSE, and WebSockets?
18. Why does SSE use blank lines?
19. What does `StreamingHttpResponse` do?
20. What is the difference between `iter_text()` and `iter_lines()`?
21. Why do we use `raise_for_status()`?

## Frontend

22. What is React?
23. What does Next.js add to React?
24. What is the difference between props and state?
25. What problem does TanStack Query solve?
26. What problem does Jotai solve?
27. What is the difference between Tailwind CSS and shadcn/ui?

## AI

28. What is an AI agent?
29. How does an agent decide to call a tool?
30. What is the difference between a prompt and a hook?
31. What is MCP?
32. What are embeddings?
33. What is RAG?
34. What is a Langfuse trace?
35. Why are guardrails important?

## Production thinking

36. What happens if RabbitMQ is unavailable?
37. What happens if a Celery worker dies while processing a task?
38. Why should temporary Redis data have an expiry policy?
39. How should a streaming endpoint handle a client disconnect?
40. How would you trace a request from the frontend through Django to the AI service?

---

# 30. Final Mental Model

The most important thing is to understand how the technologies fit together rather than memorizing isolated definitions.

```text
FRONTEND
React + Next.js
TanStack Query + Jotai
Tailwind CSS + shadcn/ui
        |
        | HTTP / SSE / WebSockets
        v
APPLICATION BACKEND
Django + Django REST Framework
        |
        +-------------------------+
        |                         |
        v                         v
BACKGROUND PROCESSING         AI SERVICE
Celery                        FastAPI
RabbitMQ                      Claude Agent SDK
Redis                         MCP
        |                         |
        v                         v
Background tasks              Tools / RAG / Model
        |                         |
        +------------+------------+
                     |
                     v
              DATA SYSTEMS
       Databases / SQL / BigQuery
                     |
                     v
              OBSERVABILITY
             Logs / Langfuse
```

This is a conceptual map of the technologies and their possible relationships, not a claim that every component participates in every request or that every connection shown is already verified in the production codebase.

**The real learning objective:** Given a new feature or bug, be able to trace the request, identify the responsible service, understand the data flow, make a small change, test it, and explain what you changed and why.