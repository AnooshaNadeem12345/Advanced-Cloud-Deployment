# Research: AI Chatbot Layer

**Feature**: 004-ai-chatbot
**Date**: 2026-04-07

## R1: OpenAI Agents SDK Integration with FastAPI

**Decision**: Use the OpenAI Agents SDK to create a fresh agent instance per request, passing conversation history as a list of message objects. No persistent agent state between requests.

**Rationale**: The constitution requires zero in-memory state. Creating a new agent per request ensures no stale context. The Agents SDK supports passing a `handoff` pattern where the agent receives system instructions, tool definitions, and conversation history in a single `run()` call.

**Alternatives considered**:
- **A. Persistent agent with in-memory context**: Rejected — violates Constitution Principle VII (zero in-memory state).
- **B. Direct OpenAI API calls without Agents SDK**: Rejected — loses structured tool-calling, intent mapping, and error handling the SDK provides.
- **C. Agents SDK with request-scoped context**: Chosen — stateless, compliant with constitution, and leverages SDK's native tool-calling.

**Implementation pattern**:
```python
from openai_agents import Agent, Runner

async def run_agent(user_message: str, history: list[dict], tools: list) -> AgentResult:
    agent = Agent(
        name="Task Assistant",
        instructions=SYSTEM_PROMPT,
        tools=tools,
        model="gpt-4o",
    )
    result = await Runner.run(agent, input=user_message, context={"history": history})
    return result
```

---

## R2: Official MCP SDK Server Initialization

**Decision**: Use the official MCP Python SDK to create a server with 5 registered tools. The server runs in-process (not a separate process) and is invoked by the agent runner directly.

**Rationale**: In-process MCP server avoids network overhead and simplifies deployment. The official MCP SDK supports Python-native tool registration with JSON Schema validation. Each tool is a separate Python module imported and registered in `server.py`.

**Alternatives considered**:
- **A. Separate MCP server process**: Rejected — adds deployment complexity and network latency for a single-tenant todo app.
- **B. Custom tool-calling without MCP SDK**: Rejected — violates Constitution Principle VIII (MCP tools are the only layer touching task DB for AI ops).
- **C. In-process MCP server with SDK**: Chosen — zero network overhead, clean tool separation, SDK-enforced schema validation.

**Implementation pattern**:
```python
from mcp.server import Server
from mcp.server.stdio import stdio_server
from .tools.add_task import add_task_tool
from .tools.list_tasks import list_tasks_tool
# ... other tools

server = Server("task-mcp-server")
server.add_tool(add_task_tool)
server.add_tool(list_tasks_tool)
# ... register all 5 tools
```

---

## R3: Conversation History Hydration

**Decision**: On every chat request, fetch all messages for the given `conversation_id` from the database, format them as `{"role": "user"|"assistant", "content": "..."}` list, and pass them to the agent as conversation context.

**Rationale**: Constitution Principle IX requires fetching history from DB on every request. This ensures conversation survives server restarts. Messages are ordered by `created_at ASC` to preserve chronological context for the agent.

**Alternatives considered**:
- **A. Summarize history and cache in memory**: Rejected — violates zero in-memory state rule.
- **B. Pass only last N messages**: Rejected — loses full context for multi-turn task management conversations.
- **C. Full history fetch every request**: Chosen — constitutionally compliant, and task conversations are typically short enough that full history is performant.

**Implementation pattern**:
```python
# In chat endpoint:
messages = await message_repo.get_by_conversation(conversation_id, user_id)
history = [{"role": m.role, "content": m.content} for m in messages]
result = await run_agent(user_message, history, mcp_tools)
```

---

## R4: ChatKit Frontend Setup

**Decision**: Embed OpenAI ChatKit in a Next.js page (`/chat`) configured to call our custom `POST /api/{user_id}/chat` endpoint. The ChatKit `messageAdapter` is overridden to send requests to our backend instead of OpenAI's API.

**Rationale**: ChatKit provides a production-ready chat UI with minimal customization. Overriding the message adapter lets us route through our backend (which handles auth, persistence, and agent invocation) while keeping ChatKit's rendering and interaction model.

**Alternatives considered**:
- **A. Build custom chat UI from scratch**: Rejected — significant UI effort for a hackathon; ChatKit provides 90% of what we need.
- **B. Use ChatKit with default OpenAI endpoint**: Rejected — our backend must intercept for auth, persistence, and MCP tool routing.
- **C. ChatKit with custom message adapter**: Chosen — minimal code, full backend control, production-quality UI.

**Implementation pattern**:
```tsx
// frontend/src/app/chat/page.tsx
import { Chat } from "@openai/chatkit";

export default function ChatPage() {
  return (
    <Chat
      messageAdapter={ourCustomAdapter}  // POSTs to our backend
      userId={currentUserId}
      conversationId={storedConversationId}
      onConversationIdChange={saveConversationId}
    />
  );
}
```

---

## R5: Dependency Versions

**Decision**: Pin compatible versions for new dependencies:
- `openai-agents>=0.0.3` (or latest stable)
- `mcp>=1.0.0` (official Python SDK)
- `openai-chatkit` (latest stable)

**Rationale**: Using latest stable ensures access to current tool-calling APIs and MCP protocol support. Versions will be confirmed during implementation.

**Alternatives considered**: Not applicable — this is standard dependency selection.

---

## Resolved Clarifications

| # | Topic | Resolution |
|---|-------|-----------|
| 1 | Agent model selection | `gpt-4o` — best balance of tool-calling accuracy and latency |
| 2 | MCP server deployment model | In-process (not standalone) — simpler, lower latency |
| 3 | Conversation history scope | Full history fetched every request — constitutionally compliant |
| 4 | Frontend chat UI | OpenAI ChatKit with custom message adapter |
| 5 | Agent state management | Stateless — new agent instance per request, no shared context |
