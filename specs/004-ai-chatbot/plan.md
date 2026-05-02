# Implementation Plan: AI Chatbot Layer

**Branch**: `004-ai-chatbot` | **Date**: 2026-04-07 | **Spec**: [specs/004-ai-chatbot/spec.md](spec.md)
**Input**: Feature specification from `/specs/004-ai-chatbot/spec.md`

**Note**: This plan extends the backend only. Specs 1–3 files MUST NOT be modified.

## Summary

Build a stateless AI chatbot feature that lets users manage tasks through natural language. A FastAPI chat endpoint receives messages, routes them through an OpenAI Agent powered by the Agents SDK, which invokes MCP tools (add_task, list_tasks, complete_task, delete_task, update_task) to interact with the existing task database. All conversations and messages persist in new DB tables (conversations, messages) so sessions survive server restarts. Zero in-memory state.

## Technical Context

**Language/Version**: Python 3.12
**Primary Dependencies**: OpenAI Agents SDK, Official MCP SDK (Python), FastAPI (extend), SQLModel
**Storage**: Neon Serverless PostgreSQL — new tables: `conversations`, `messages` (existing `tasks` table reused read/write via MCP tools)
**Testing**: pytest + pytest-asyncio (reuse existing test infrastructure)
**Target Platform**: Linux server (same as Specs 1–3)
**Project Type**: Web application (backend API extension + frontend ChatKit UI)
**Performance Goals**: ≤5s p95 response time for chat endpoint (includes AI agent round-trip)
**Constraints**: Stateless server — zero in-memory conversation state; MCP tools are ONLY layer touching task DB; every MCP tool filters by user_id; no raw SQL — SQLModel only; reuse JWT auth from Spec 2
**Scale/Scope**: Single-user conversations; one conversation per request cycle; no automated retention policy at this stage

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Justification |
|-----------|--------|---------------|
| I. Independent Specifications | ✅ Pass | Spec 4 is independently testable — chat endpoint can be invoked without frontend |
| II. Separation of Concerns | ✅ Pass | Agent handles intent mapping, MCP tools handle DB access, repos handle persistence. No cross-layer leakage. |
| III. Service Communication | ✅ Pass | Chat endpoint is REST; MCP server communicates locally via SDK; no cross-service DB access |
| IV. Layered Backend Structure | ✅ Pass | Routes → Agent → MCP → Repositories → DB. No ORM in route handlers. No business logic in repos. |
| V. User Ownership Enforcement | ✅ Pass | Every MCP tool accepts and filters by user_id. Conversation/Message repos filter by user_id. |
| VI. Structured Error Handling | ✅ Pass | Agent errors, MCP tool errors, and DB errors caught and returned as standardized APIResponse |
| VII. AI Chatbot Architecture | ✅ Pass (new) | Stateless endpoint, zero in-memory state, Routes → Agent → MCP → Repos → DB flow |
| VIII. MCP Tool Governance | ✅ Pass (new) | MCP tools are only layer touching task DB for AI ops; every tool filters by user_id; intent-to-action mapping defined |
| IX. Conversation Persistence | ✅ Pass (new) | All messages stored in DB on every request; history fetched from DB on every request |

**Gate result: ALL PASS — proceed to Phase 0**

## Project Structure

### Documentation (this feature)

```text
specs/004-ai-chatbot/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
└── tasks.md             # Phase 2 output (from /sp.tasks)
```

### Source Code (repository root)

```text
backend/
├── alembic/
│   └── versions/
│       └── 002_create_conversations_and_messages_tables.py   # NEW migration
├── src/
│   ├── api/
│   │   └── chat.py                          # NEW: POST /api/{user_id}/chat
│   ├── mcp/
│   │   ├── server.py                        # NEW: MCP server init + registration
│   │   └── tools/
│   │       ├── __init__.py
│   │       ├── add_task.py                  # NEW: add_task MCP tool
│   │       ├── list_tasks.py                # NEW: list_tasks MCP tool
│   │       ├── complete_task.py             # NEW: complete_task MCP tool
│   │       ├── delete_task.py               # NEW: delete_task MCP tool
│   │       └── update_task.py               # NEW: update_task MCP tool
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── runner.py                        # NEW: agent creation + execution
│   │   └── prompts.py                       # NEW: system prompt + intent mapping
│   ├── models/
│   │   ├── conversation.py                  # NEW: Conversation SQLModel
│   │   └── message.py                       # NEW: Message SQLModel
│   ├── repositories/
│   │   ├── conversation_repository.py       # NEW: conversation CRUD
│   │   └── message_repository.py            # NEW: message CRUD
│   ├── schemas/
│   │   └── chat.py                          # NEW: ChatRequest, ChatResponse schemas
│   ├── core/
│   │   └── config.py                        # MODIFY: add OPENAI_API_KEY, MCP_SERVER_URL
│   └── main.py                              # MODIFY: register chat router
└── tests/
    ├── test_chat_endpoint.py                # NEW: endpoint integration tests
    ├── test_mcp_tools.py                    # NEW: MCP tool unit tests
    └── test_agent_runner.py                 # NEW: agent runner tests

frontend/
└── src/
    └── app/
        └── chat/
            └── page.tsx                     # NEW: ChatKit UI page
```

**Structure Decision**: Web application pattern — backend extension (new files only, no Spec 1–3 modifications) plus new frontend chat page. MCP tools live in their own `mcp/` directory to enforce constitutional separation. Agent layer sits between routes and MCP tools.

## Complexity Tracking

> No constitution violations detected. All new layers follow established patterns.

---

## Phase 0: Research

### Research Topics

1. **OpenAI Agents SDK integration with FastAPI** — How to create and run agents statelessly per request, passing conversation history as context.
2. **Official MCP SDK server initialization** — How to register tools, define tool schemas, and wire the MCP server to the agent.
3. **Conversation history hydration pattern** — How to fetch prior messages from DB, format them as conversation context, and pass them to the agent on every request.
4. **ChatKit frontend setup** — How to embed OpenAI ChatKit in a Next.js page and wire it to our custom backend endpoint (not OpenAI's API directly).

### Findings (research.md)

See [`research.md`](research.md) for resolved clarifications with decisions, rationale, and alternatives.

---

## Phase 1: Design & Contracts

### Data Model

See [`data-model.md`](data-model.md) for full entity definitions, field-level validation rules, and relationship diagrams.

**Summary**:
- **Conversation**: `id (UUID PK)`, `user_id (UUID, indexed)`, `created_at (datetime)`, `updated_at (datetime)`
- **Message**: `id (UUID PK)`, `user_id (UUID, indexed)`, `conversation_id (UUID FK → conversations.id, indexed)`, `role (str: "user"|"assistant")`, `content (str)`, `created_at (datetime)`

### API Contracts

See [`contracts/openapi.yaml`](contracts/openapi.yaml) for full OpenAPI 3.1 schema.

**Chat Endpoint**:
```
POST /api/{user_id}/chat
Authorization: Bearer <JWT>
Request Body: { "conversation_id": "uuid|null", "message": "string" }
Response 200: { "success": true, "data": { "conversation_id": "uuid", "response": "string", "tool_calls": [{"tool": "add_task", "args": {...}}] }, ... }
Response 401: Missing/invalid token
Response 403: user_id mismatch
Response 422: Validation error (empty message)
Response 500: AI agent or MCP server error
```

### Stateless Request Cycle

```
1. Client → POST /api/{user_id}/chat { conversation_id?, message }
2. Validate JWT → verify user_id matches URL param
3. If no conversation_id → CREATE new Conversation record
4. FETCH all prior messages for this conversation_id from DB
5. STORE user message as new Message record
6. BUILD agent context: system prompt + conversation history + user message
7. RUN agent → agent selects MCP tool based on intent
8. MCP tool executes → reads/writes task DB (filtered by user_id)
9. STORE assistant response as new Message record
10. UPDATE conversation.updated_at
11. RETURN { conversation_id, response, tool_calls }
```

### Agent Context Update

Run `.specify/scripts/powershell/update-agent-context.ps1 -AgentType qwen` to add new technology references (OpenAI Agents SDK, MCP SDK, ChatKit) to the agent-specific context file.

### Quickstart

See [`quickstart.md`](quickstart.md) for local development setup instructions.

---

## Implementation Order

1. **Migrations** — `002_create_conversations_and_messages_tables.py`
2. **Models** — `conversation.py`, `message.py`
3. **Repositories** — `conversation_repository.py`, `message_repository.py`
4. **Config** — Add `OPENAI_API_KEY`, `MCP_SERVER_URL` to Settings
5. **Schemas** — `chat.py` (ChatRequest, ChatResponse)
6. **MCP Server** — `server.py` init + tool registration
7. **MCP Tools** — `add_task`, `list_tasks`, `complete_task`, `delete_task`, `update_task`
8. **Agent** — `runner.py` + `prompts.py`
9. **Chat Endpoint** — `api/chat.py` (POST /api/{user_id}/chat)
10. **Main** — Register chat router in `main.py`
11. **ChatKit UI** — Frontend page wiring
12. **Tests** — Endpoint, MCP tools, agent runner
