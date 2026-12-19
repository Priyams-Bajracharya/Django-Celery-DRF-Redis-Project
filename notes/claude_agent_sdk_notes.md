# Claude Agent SDK (Python): Complete Beginner-to-Builder Guide

> Goal: after reading this, you can build a working AI agent with tools, permissions,
> streaming, hooks and subagents, and plug it into a FastAPI backend.

---

## 1. What is the Claude Agent SDK?

**Simple version:** A normal Claude API call is like **texting an expert**: you ask, they reply, done.
The Agent SDK is like **hiring an intern with a toolbox**: you give a task, and they
*think → use a tool → look at the result → think again → use another tool…* until the job is done.

| | Claude API (Messages) | Claude Agent SDK |
|---|---|---|
| What you get | One reply per call | A full **agent loop** |
| Tools | You run the loop yourself | SDK runs the loop for you |
| Built-in tools | None | Read, Write, Edit, Bash, Grep, Glob, WebSearch, WebFetch… |
| Memory across turns | You manage it | Sessions handled for you |
| Best for | Chat, single answers | Tasks: "analyze this data", "fix this bug" |

The SDK is the **same engine that powers Claude Code**, packaged as a Python library.

---

## 2. The Agent Loop (the core idea)

**Analogy: a chef cooking a new dish**
1. Reads the order (your prompt)
2. Decides what to do ("I need to check the fridge") → **tool call**
3. Looks at the result ("we have eggs") → **tool result**
4. Decides the next step, and repeats
5. Serves the dish → **final result**

```
Your prompt
   ↓
Claude thinks ──► calls a tool ──► tool runs ──► result goes back to Claude
   ↑                                                     │
   └─────────────────────── repeats ─────────────────────┘
   ↓ (when done)
Final answer (ResultMessage)
```

You don't write this loop. The SDK does. You just **configure** it (which tools,
what rules, what instructions) and **read the messages** it streams back.

---

## 3. Install & Setup

Requirements: **Python 3.10+**. The Claude Code CLI comes bundled with the SDK package.

```bash
# with uv (recommended)
uv add claude-agent-sdk

# or with pip
pip install claude-agent-sdk
```

Set your API key (from the Claude Console):

```bash
# Linux / macOS / Git Bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

Or put it in a `.env` file and load it with `python-dotenv`. **Never commit this key.**

---

## 4. Your First Agent: `query()`

`query()` = **one task, one fresh session**. It's the simplest entry point.

```python
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions

async def main():
    options = ClaudeAgentOptions(
        system_prompt="You are a helpful Python expert. Be concise.",
        max_turns=5,
    )
    async for message in query(prompt="What is a Python decorator?", options=options):
        print(message)

asyncio.run(main())
```

**Why `async for`?** The agent produces messages *over time* (thinking, tool calls,
results). `async for` lets you handle each one **as it arrives**, like reading chat
messages as they pop in rather than waiting for the whole conversation.

---

## 5. Understanding Messages (what comes back)

Everything the agent does arrives as a **message object**.

| Message | What it means | Analogy |
|---|---|---|
| `SystemMessage` | Setup info (session started, tools available) | Intern clocking in |
| `AssistantMessage` | Claude speaking or calling a tool | Intern talking / grabbing a tool |
| `UserMessage` | Tool results being fed back | The tool's output handed back |
| `ResultMessage` | **Final** message: result, cost, turns, session_id | Intern's final report + invoice |

Inside `AssistantMessage.content` are **blocks**:

| Block | Fields | Meaning |
|---|---|---|
| `TextBlock` | `text` | Claude's words |
| `ToolUseBlock` | `id`, `name`, `input` | "I'm calling this tool with these inputs" |
| `ToolResultBlock` | `tool_use_id`, `content`, `is_error` | What the tool returned |
| `ThinkingBlock` | `thinking` | Claude's reasoning (thinking-capable models) |

### Pretty-printing an agent run

```python
import asyncio
from claude_agent_sdk import (
    query, ClaudeAgentOptions,
    AssistantMessage, ResultMessage, TextBlock, ToolUseBlock,
)

async def main():
    options = ClaudeAgentOptions(allowed_tools=["Read", "Glob", "Grep"], max_turns=10)

    async for msg in query(prompt="List the Python files here and summarize one.", options=options):
        if isinstance(msg, AssistantMessage):
            for block in msg.content:
                if isinstance(block, TextBlock):
                    print(f"🤖 {block.text}")
                elif isinstance(block, ToolUseBlock):
                    print(f"🔧 Using {block.name} with {block.input}")
        elif isinstance(msg, ResultMessage):
            print(f"\n✅ Done in {msg.num_turns} turns | cost: ${msg.total_cost_usd} | session: {msg.session_id}")

asyncio.run(main())
```

> ⚠️ **Don't use `break`** to exit the message loop early. Let it finish, or use
> `ClaudeSDKClient.interrupt()` (section 11).

---

## 6. `ClaudeAgentOptions`: the control panel

| Option | What it does | Example |
|---|---|---|
| `system_prompt` | The agent's role and rules | `"You are a SQL analyst..."` |
| `model` | Which Claude model | `"claude-sonnet-5-5"` |
| `max_turns` | Max loop rounds (safety limit) | `10` |
| `allowed_tools` | Tools auto-approved (no prompt) | `["Read", "Grep"]` |
| `disallowed_tools` | Tools blocked | `["Bash", "Write"]` |
| `permission_mode` | How approvals work (section 8) | `"dontAsk"` |
| `cwd` | Folder the agent works in | `"/path/to/project"` |
| `mcp_servers` | Extra tool servers (sections 9 & 10) | `{"db": server}` |
| `hooks` | Code that runs before/after events (section 13) | `{"PreToolUse": [...]}` |
| `agents` | Subagent definitions (section 14) | `{"reviewer": AgentDefinition(...)}` |
| `include_partial_messages` | Token-by-token streaming (section 12) | `True` |
| `resume` | Continue an old session | `"<session_id>"` |
| `can_use_tool` | Your own approve/deny function | `my_checker` |
| `setting_sources` | Load settings/CLAUDE.md from disk | `["project"]` |

`system_prompt` can also *extend* Claude Code's built-in prompt:

```python
system_prompt={"type": "preset", "preset": "claude_code", "append": "Always write tests."}
```

---

## 7. Built-in Tools

| Tool | Does | Risk |
|---|---|---|
| `Read` | Read files | Low |
| `Glob` | Find files by pattern (`**/*.py`) | Low |
| `Grep` | Search file contents (regex) | Low |
| `WebSearch` / `WebFetch` | Search / read web pages | Low–Med |
| `Write` / `Edit` | Create / change files | **Medium** |
| `Bash` | Run shell commands | **High** |
| `Agent` | Launch subagents | Depends |

**Rule of thumb:** give the **fewest tools needed**. A data-analyst agent doesn't need `Bash`.

---

## 8. Permissions: who approves tool use?

**Analogy:** a new employee. Some actions they can do freely (reading docs), some
need a manager's OK (deleting files), some are banned (accessing payroll).

### Permission modes

| Mode | Behavior |
|---|---|
| `"default"` | Asks for approval when a tool isn't pre-approved |
| `"acceptEdits"` | Auto-approves file edits |
| `"plan"` | Plans only, makes no changes |
| `"dontAsk"` | Never prompts: anything not pre-approved is denied |
| `"bypassPermissions"` | Approves everything ⚠️ (only in sandboxes) |

> 💡 **On a server (FastAPI/Celery) there's no human to click "approve."**
> Use `permission_mode="dontAsk"` + an explicit `allowed_tools` list.

### Allow / deny lists

```python
options = ClaudeAgentOptions(
    allowed_tools=["Read", "Grep", "Glob"],   # auto-approved
    disallowed_tools=["Bash(rm *)"],          # block matching calls
    permission_mode="dontAsk",
)
```

### Custom approval logic: `can_use_tool`

```python
from claude_agent_sdk import PermissionResultAllow, PermissionResultDeny

async def my_checker(tool_name, tool_input, context):
    if tool_name == "Write" and tool_input.get("file_path", "").endswith(".env"):
        return PermissionResultDeny(message="Never touch .env files")
    return PermissionResultAllow()

options = ClaudeAgentOptions(can_use_tool=my_checker)
```

Note: `can_use_tool` is only called when a call **isn't** already approved by
`allowed_tools`, rules, or the permission mode.

---

## 9. Custom Tools: give the agent YOUR abilities

This is where agents become useful: **your** database, **your** API, **your** business logic.

**Analogy:** adding a new tool to the intern's toolbox, with a label saying what it does.
Claude reads the **name + description** to decide when to use it, so write them clearly.

### Step 1: Define tools with `@tool`

```python
from typing import Any
from claude_agent_sdk import tool

@tool("get_weather", "Get current weather for a city", {"city": str})
async def get_weather(args: dict[str, Any]) -> dict[str, Any]:
    city = args["city"]
    # call a real API here
    return {"content": [{"type": "text", "text": f"{city}: 18°C, clear"}]}
```

`@tool(name, description, input_schema)`:
- **name**: what Claude calls it
- **description**: when and why to use it (the most important part!)
- **input_schema**: argument names and types, e.g. `{"a": float, "b": float}`

**Return format** is always:
```python
{"content": [{"type": "text", "text": "..."}]}
```

**Returning an error** (so Claude knows it failed and can retry or fix it):
```python
return {"content": [{"type": "text", "text": "City not found"}], "is_error": True}
```

### Step 2: Bundle tools into an in-process MCP server

```python
from claude_agent_sdk import create_sdk_mcp_server

weather_server = create_sdk_mcp_server(
    name="weather",
    version="1.0.0",
    tools=[get_weather],
)
```

### Step 3: Plug it in and allow it

```python
options = ClaudeAgentOptions(
    mcp_servers={"weather": weather_server},
    allowed_tools=["mcp__weather__get_weather"],   # naming: mcp__<server>__<tool>
)
```

> 🔑 **Tool naming rule:** `mcp__<server key>__<tool name>`.
> This is the #1 beginner mistake. If the name doesn't match, the tool won't be allowed.

---

## 10. External MCP Servers

MCP (Model Context Protocol) is like **USB for AI tools**: any MCP server plugs into any
MCP-compatible agent. There are ready-made servers for Postgres, GitHub, filesystems and more.

```python
options = ClaudeAgentOptions(
    mcp_servers={
        # runs as a separate process (stdio)
        "filesystem": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-filesystem", "/tmp"],
        },
        # your own in-process server
        "weather": weather_server,
    },
    allowed_tools=["mcp__weather__get_weather", "mcp__filesystem__read_file"],
)
```

| Type | When to use |
|---|---|
| In-process (`create_sdk_mcp_server`) | Your own Python tools: fastest, simplest |
| stdio / HTTP server | Reusing existing MCP servers or other languages |

---

## 11. Multi-turn Conversations: `ClaudeSDKClient`

`query()` forgets everything after each call. `ClaudeSDKClient` **keeps the conversation**.

**Analogy:** `query()` = calling a helpline (a new agent every time).
`ClaudeSDKClient` = your own assistant who remembers what you said earlier.

```python
import asyncio
from claude_agent_sdk import ClaudeSDKClient, ClaudeAgentOptions, AssistantMessage, TextBlock

async def main():
    options = ClaudeAgentOptions(system_prompt="You are a friendly tutor.")

    async with ClaudeSDKClient(options) as client:
        await client.query("My name is Priyams. What is Redis?")
        async for msg in client.receive_response():
            if isinstance(msg, AssistantMessage):
                for b in msg.content:
                    if isinstance(b, TextBlock):
                        print(b.text)

        await client.query("What's my name, and how is Redis used with Celery?")
        async for msg in client.receive_response():   # remembers your name!
            if isinstance(msg, AssistantMessage):
                for b in msg.content:
                    if isinstance(b, TextBlock):
                        print(b.text)

asyncio.run(main())
```

| Method | Does |
|---|---|
| `connect()` / `disconnect()` | Start/stop (automatic with `async with`) |
| `query(prompt)` | Send a message |
| `receive_response()` | Read messages until the `ResultMessage` |
| `interrupt()` | Stop the current task mid-way |

| Feature | `query()` | `ClaudeSDKClient` |
|---|---|---|
| Memory between calls | ❌ | ✅ |
| Interrupt | ❌ | ✅ |
| Best for | One-off tasks, Celery jobs | Chat apps, interactive sessions |

---

## 12. Streaming Token-by-Token

By default you get whole messages. For a **typing effect** in your UI:

```python
from claude_agent_sdk import query, ClaudeAgentOptions, StreamEvent

options = ClaudeAgentOptions(include_partial_messages=True)

async for msg in query(prompt="Explain SSE in 3 lines", options=options):
    if isinstance(msg, StreamEvent):
        event = msg.event                       # raw Claude API stream event (dict)
        if event.get("type") == "content_block_delta":
            delta = event.get("delta", {})
            if delta.get("type") == "text_delta":
                print(delta["text"], end="", flush=True)
```

---

## 13. Hooks: run your code at key moments

**Analogy:** security guards and loggers at the door. Before or after every tool use,
your function runs and can **log, block, or modify** the action.

| Hook event | When it fires |
|---|---|
| `PreToolUse` | Before a tool runs (can **deny**) |
| `PostToolUse` | After a tool succeeds |
| `PostToolUseFailure` | After a tool fails |
| `UserPromptSubmit` | When a prompt is sent |
| `Stop` / `SubagentStop` | When the agent/subagent finishes |

```python
from typing import Any
from claude_agent_sdk import query, ClaudeAgentOptions, HookMatcher, HookContext

async def block_dangerous_bash(input_data: dict[str, Any], tool_use_id: str | None, context: HookContext):
    command = input_data["tool_input"].get("command", "")
    if "rm -rf" in command:
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": "Dangerous command blocked",
            }
        }
    return {}   # empty dict = allow, carry on

async def log_tool(input_data, tool_use_id, context):
    print(f"[audit] {input_data.get('tool_name')}")
    return {}

options = ClaudeAgentOptions(
    hooks={
        "PreToolUse": [
            HookMatcher(matcher="Bash", hooks=[block_dangerous_bash]),  # only Bash
            HookMatcher(hooks=[log_tool]),                             # every tool
        ],
    }
)
```

Typical uses: audit logs, blocking risky actions, sending traces to Langfuse, adding context.

---

## 14. Subagents: a team of specialists

**Analogy:** a project manager (main agent) delegating to specialists: a researcher,
a reviewer, a tester. Each gets its **own instructions, tools and clean context**.

```python
from claude_agent_sdk import ClaudeAgentOptions, AgentDefinition

options = ClaudeAgentOptions(
    agents={
        "code-reviewer": AgentDefinition(
            description="Reviews code for bugs and style issues. Use after code changes.",
            prompt="You are a strict senior reviewer. Report issues with file and line.",
            tools=["Read", "Grep", "Glob"],
        ),
        "sql-expert": AgentDefinition(
            description="Writes and optimizes SQL queries.",
            prompt="You are a SQL expert. Prefer simple, readable queries.",
            tools=["Read"],
        ),
    },
)
```

> ⚠️ `AgentDefinition` fields are **camelCase** (`maxTurns`, `disallowedTools`),
> unlike the snake_case in `ClaudeAgentOptions`. Using snake_case raises `TypeError`.

The main agent decides when to delegate, based on each `description`.

---

## 15. Sessions: resume later

Every run has a `session_id` (in `ResultMessage`). Save it, then continue later:

```python
options = ClaudeAgentOptions(resume="<saved-session-id>")
async for msg in query(prompt="Continue where we left off", options=options):
    ...
```

Useful for "continue this analysis" features: store `session_id` per job in your database.

---

## 16. Error Handling

```python
from claude_agent_sdk import query, CLINotFoundError, ProcessError, ResultError, CLIJSONDecodeError

try:
    async for msg in query(prompt="Hello"):
        print(msg)
except CLINotFoundError:
    print("CLI missing → pip install --force-reinstall claude-agent-sdk")
except ResultError as e:          # catch BEFORE ProcessError (it's a subclass)
    print(f"Run ended with error: {e.terminal_reason or e.subtype}")
except ProcessError as e:
    print(f"Process failed, exit code {e.exit_code}")
except CLIJSONDecodeError as e:
    print(f"Bad response: {e}")
```

Common `ResultMessage.subtype` values: `success`, `error_max_turns`,
`error_during_execution`, `error_max_budget_usd`.

---

## 17. Real Project: AI Data Analyst + FastAPI + SSE

This is the Mini Denzing pattern: a user asks a question → the agent queries the
database with safe tools → the answer streams to the browser.

```python
# analyst.py
import json
import sqlite3
from typing import Any

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from claude_agent_sdk import (
    query, tool, create_sdk_mcp_server, ClaudeAgentOptions,
    AssistantMessage, ResultMessage, TextBlock, ToolUseBlock,
)

DB_PATH = "shop.db"

def run_readonly(sql: str) -> list[tuple]:
    # mode=ro → the database itself refuses writes (defense in depth)
    with sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True) as conn:
        return conn.execute(sql).fetchmany(50)

# ---------- Tools ----------
@tool("list_tables", "List all tables and their columns in the database", {})
async def list_tables(args: dict[str, Any]) -> dict[str, Any]:
    rows = run_readonly("SELECT name, sql FROM sqlite_master WHERE type='table'")
    text = "\n\n".join(f"{name}:\n{ddl}" for name, ddl in rows)
    return {"content": [{"type": "text", "text": text}]}

@tool("run_sql", "Run a read-only SELECT query and return up to 50 rows", {"sql": str})
async def run_sql(args: dict[str, Any]) -> dict[str, Any]:
    sql = args["sql"].strip()
    if not sql.lower().startswith("select"):
        return {"content": [{"type": "text", "text": "Only SELECT queries are allowed."}], "is_error": True}
    try:
        rows = run_readonly(sql)
        return {"content": [{"type": "text", "text": json.dumps(rows, default=str)}]}
    except Exception as e:
        return {"content": [{"type": "text", "text": f"SQL error: {e}"}], "is_error": True}

db_server = create_sdk_mcp_server(name="db", tools=[list_tables, run_sql])

OPTIONS = ClaudeAgentOptions(
    system_prompt=(
        "You are a data analyst. First call list_tables to learn the schema, "
        "then write SELECT queries with run_sql. Answer clearly with numbers. "
        "If a query fails, read the error and fix it."
    ),
    mcp_servers={"db": db_server},
    allowed_tools=["mcp__db__list_tables", "mcp__db__run_sql"],
    permission_mode="dontAsk",   # server: no human to approve → deny anything else
    max_turns=10,
)

# ---------- SSE streaming ----------
def sse(data: dict) -> str:
    return f"data: {json.dumps(data)}\n\n"

async def event_stream(question: str):
    try:
        async for msg in query(prompt=question, options=OPTIONS):
            if isinstance(msg, AssistantMessage):
                for block in msg.content:
                    if isinstance(block, TextBlock):
                        yield sse({"type": "text", "text": block.text})
                    elif isinstance(block, ToolUseBlock):
                        yield sse({"type": "tool", "name": block.name, "input": block.input})
            elif isinstance(msg, ResultMessage):
                yield sse({"type": "done", "turns": msg.num_turns, "cost": msg.total_cost_usd})
    except Exception as e:
        yield sse({"type": "error", "message": str(e)})

app = FastAPI()

@app.get("/ask")
async def ask(q: str):
    return StreamingResponse(event_stream(q), media_type="text/event-stream")
```

Run and test:
```bash
uv run uvicorn analyst:app --port 8002
curl -N "http://localhost:8002/ask?q=Which%20product%20sold%20the%20most%20last%20month?"
```

**What happens step by step:**
1. The request hits `/ask` → `query()` starts the agent loop
2. Claude calls `list_tables` → learns the schema
3. Claude writes SQL → calls `run_sql` → gets rows (or an error → fixes the SQL → retries)
4. Claude writes the answer → each piece is streamed as an SSE `data:` line
5. `ResultMessage` → a `done` event with cost and turns

**Fitting it into Django + Celery:** run the agent inside a Celery task, push each
event into Redis (pub/sub or a list), and have an SSE endpoint relay those events to
the browser. That's the same relay pattern as your Slice 2.

---

## 18. Best Practices & Gotchas

**Design**
- ✅ Write **clear tool descriptions**. Claude chooses tools based on them.
- ✅ Give the **minimum tools** needed (least privilege).
- ✅ Always set `max_turns`, so a confused agent can't loop forever and burn money.
- ✅ Return **helpful error text** with `is_error: True`, so the agent can self-correct.
- ✅ Put role, rules and output format in `system_prompt`.

**Security**
- 🔒 Enforce safety in the **tool code and database** (read-only connection), not just in the prompt.
- 🔒 Never use `bypassPermissions` in production.
- 🔒 Keep `ANTHROPIC_API_KEY` in env vars or a secrets manager, never in code or Git.
- 🔒 Treat user input and tool outputs as untrusted data.

**Common mistakes**
| Mistake | Fix |
|---|---|
| Tool never gets called | Check the `mcp__<server>__<tool>` name in `allowed_tools` |
| Agent hangs on a server | Use `permission_mode="dontAsk"` + `allowed_tools` |
| `TypeError` in `AgentDefinition` | Use camelCase fields |
| `break` inside the message loop | Let the loop finish, or use `interrupt()` |
| Costs creep up | Use `max_turns`, a smaller model for simple tasks, log `total_cost_usd` |
| `ResultError` not caught | Catch it **before** `ProcessError` |

**Observability:** log every tool call (hooks) and `ResultMessage` cost and turns. Later,
send them to **Langfuse** to see traces of every agent run.

---

## 19. Cheat Sheet

```python
from claude_agent_sdk import (
    query, ClaudeSDKClient, ClaudeAgentOptions,           # run agents
    tool, create_sdk_mcp_server,                          # custom tools
    AgentDefinition, HookMatcher,                         # subagents, hooks
    AssistantMessage, UserMessage, SystemMessage, ResultMessage, StreamEvent,
    TextBlock, ToolUseBlock, ToolResultBlock,
    PermissionResultAllow, PermissionResultDeny,
)
```

| I want to… | Use |
|---|---|
| Run one task | `query(prompt, options)` |
| Have a conversation | `ClaudeSDKClient` |
| Add my own function as a tool | `@tool` + `create_sdk_mcp_server` |
| Use an existing MCP server | `mcp_servers={"name": {"command": ...}}` |
| Restrict tools | `allowed_tools`, `disallowed_tools`, `permission_mode` |
| Block or log actions | `hooks={"PreToolUse": [HookMatcher(...)]}` |
| Delegate to specialists | `agents={"name": AgentDefinition(...)}` |
| Stream token by token | `include_partial_messages=True` → `StreamEvent` |
| Continue later | Save `ResultMessage.session_id` → `resume=` |
| Know the cost | `ResultMessage.total_cost_usd` |

---

## 20. Learning Path

1. Run the **first agent** (section 4) and print messages (section 5)
2. Build **one custom tool** (section 9): a calculator, then your DB
3. Lock it down with **permissions** (section 8)
4. Build the **FastAPI analyst** (section 17) and stream with SSE
5. Add **hooks** for logging (section 13), then Langfuse
6. Try **subagents** (section 14) and **ClaudeSDKClient** chat (section 11)

**Official docs:** code.claude.com/docs → Agent SDK (Overview, Python reference,
Custom tools, Permissions, Hooks, Subagents, Sessions)