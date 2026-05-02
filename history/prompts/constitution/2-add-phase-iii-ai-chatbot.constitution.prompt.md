---
id: 2
title: Add Phase III AI Chatbot to Constitution
stage: constitution
date: 2026-04-07
surface: agent
model: qwen-code
feature: 004-ai-chatbot
branch: main
user: Admin
command: /sp.constitution
labels: ["constitution", "ai-chatbot", "mcp", "phase-iii", "openai"]
links:
  spec: specs/004-ai-chatbot/
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - N/A
---

## Prompt

/sp.constitution ## Add Phase III (do NOT remove existing entries)

### Components
- POST /api/{user_id}/chat — stateless chat endpoint
- OpenAI Agents SDK — agent + runner
- MCP Server — Official MCP SDK, 5 tools
- ChatKit UI — OpenAI ChatKit
- New DB tables: conversations, messages

### Folder Structure (additions only)
backend/src/
├── api/chat.py
├── mcp/server.py + tools/ (add, list, complete, delete, update)
├── agent/runner.py + prompts.py
├── models/conversation.py + message.py
└── repositories/conversation + message repos
frontend/chatkit/
specs/004-ai-chatbot/

### Tech Stack
OpenAI Agents SDK | Official MCP SDK | OpenAI ChatKit

### Env Vars
OPENAI_API_KEY=
MCP_SERVER_URL=

### Hard Rules
- Never modify Specs 1–3 files
- MCP tools are only layer touching task DB
- Every MCP tool filters by user_id
- Fetch history from DB on every request
- Store every user + assistant message to DB
- Routes → Agent → MCP → Repositories → DB
- No raw SQL — SQLModel only

### New DB Models
Conversation: id, user_id, created_at, updated_at
Message: id, user_id, conversation_id, role, content, created_at

### Agent Behavior
add/create → add_task | list/show → list_tasks
complete/done → complete_task | delete/remove → delete_task
change/update → update_task

### Success Criteria
- Natural language → correct MCP tool invoked
- Conversation resumes after server restart
- Zero cross-user data access
- Server holds zero in-memory state

## Response snapshot

Updated constitution from v1.0.0 → v2.0.0 (major bump). Added three new principles:
- VII. AI Chatbot Architecture — stateless chat endpoint, agent→MCP→DB flow, zero in-memory state
- VIII. MCP Tool Governance — user_id filtering, intent-to-action mapping for all 5 MCP tools
- IX. Conversation Persistence — mandatory DB storage for all messages, history fetch on every request

Added Technology Stack subsection for AI/Agent Layer (OpenAI Agents SDK, Official MCP SDK, OpenAI ChatKit, env vars). Added New Database Models section (Conversation, Message). Added Phase III chat endpoint to API Design Standards. Embedded Phase III Hard Rules in Governance. Preserved Principles I–VI verbatim. Sync Impact Report updated at top of file.

## Outcome

- ✅ Impact: Constitution now governs Phase III AI Chatbot development with strict rules on MCP tool access, user_id filtering, conversation persistence, and zero in-memory state
- 🧪 Tests: N/A (constitution document)
- 📁 Files: Modified `.specify/memory/constitution.md` (v1.0.0 → v2.0.0)
- 🔁 Next prompts: Create spec for 004-ai-chatbot with `/sp.specify`, then plan with `/sp.plan`
- 🧠 Reflection: Version bumped MAJOR (1.0.0 → 2.0.0) because new principle set (VII–IX) materially expands governance scope. No existing principles were altered, preserving backward compatibility with Specs 1–3.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results: N/A
- Prompt variant: N/A
- Next experiment: N/A
