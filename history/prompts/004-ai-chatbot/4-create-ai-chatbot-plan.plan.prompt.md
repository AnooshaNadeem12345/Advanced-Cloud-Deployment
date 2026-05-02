---
id: 4
title: Create AI Chatbot Implementation Plan
stage: plan
date: 2026-04-07
surface: agent
model: qwen-code
feature: 004-ai-chatbot
branch: 004-ai-chatbot
user: Admin
command: /sp.plan
labels: ["plan", "ai-chatbot", "mcp", "phase-iii", "research", "data-model", "contracts"]
links:
  spec: specs/004-ai-chatbot/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/004-ai-chatbot/plan.md
  - specs/004-ai-chatbot/research.md
  - specs/004-ai-chatbot/data-model.md
  - specs/004-ai-chatbot/contracts/openapi.yaml
  - specs/004-ai-chatbot/quickstart.md
  - QWEN.md (agent context updated)
tests:
  - N/A
---

## Prompt

/sp.plan ## Context
Spec 4 (AI Chatbot) spec complete. Specs 1–3 green.
Extend backend only — no Spec 1–3 modifications.

## Research
- OpenAI Agents SDK + MCP integration
- Official MCP SDK server init
- ChatKit setup + endpoint wiring
- Conversation history hydration

## Data Model
Conversation: id, user_id, created_at, updated_at
Message: id, user_id, conversation_id, role, content, created_at

## Implementation Order
1. Migrations — conversations + messages tables
2. Repositories — conversation + message repos
3. MCP server — server.py init
4. MCP tools — add, list, complete, delete, update
5. Agent — runner.py + prompts.py
6. Chat endpoint — POST /api/{user_id}/chat
7. ChatKit UI — wire to endpoint
8. Tests

## Stateless Cycle
receive → fetch history → store user msg →
run agent → MCP tools → store response → return

## Deliverables
- plan.md | research.md | data-model.md
- contracts/openapi.yaml | quickstart.md

## Response snapshot

Created full implementation plan for AI Chatbot Layer (Spec 4).

**Plan (plan.md)**:
- Technical Context filled with concrete values (Python 3.12, OpenAI Agents SDK, MCP SDK, FastAPI, SQLModel, Neon PostgreSQL)
- Constitution Check: ALL 9 principles PASS (6 existing + 3 new Phase III principles)
- Project structure: concrete file tree with new files only — no Spec 1–3 modifications
- Stateless request cycle documented: receive → validate → create/fetch conversation → store user msg → run agent → MCP tools → store response → return
- Implementation order: 12 steps from migrations through tests

**Research (research.md)**: 5 resolved topics:
- R1: Agents SDK — stateless per-request agent creation
- R2: MCP SDK — in-process server (not standalone)
- R3: Conversation history — full DB fetch every request
- R4: ChatKit — custom message adapter routing to our backend
- R5: Dependency versions pinned

**Data Model (data-model.md)**:
- Conversation: UUID PK, user_id (indexed), created_at, updated_at (auto-refresh)
- Message: UUID PK, user_id (indexed), conversation_id (FK), role (user/assistant), content (max 10K), created_at
- State transitions, validation rules, indexing strategy, migration plan documented

**Contracts (contracts/openapi.yaml)**: Full OpenAPI 3.1 spec for POST /api/{user_id}/chat with:
- ChatRequest schema (conversation_id optional, message required)
- ChatResponse schema (conversation_id, response, tool_calls array)
- Error responses: 400, 401, 403, 404, 500
- Bearer JWT auth (reuse Spec 2)
- Examples for new/existing conversations and task creation/listing

**Quickstart (quickstart.md)**: Complete local dev setup — env vars, migrations, dependency install, test curl commands, troubleshooting table.

**Agent context updated**: Qwen Code context file updated with new tech stack (OpenAI Agents SDK, MCP SDK, ChatKit).

**Constitution Check re-evaluated post-design**: ALL 9 principles still PASS. No violations.

## Outcome

- ✅ Impact: Complete implementation plan with all Phase 0 + Phase 1 artifacts ready for /sp.tasks task breakdown
- 🧪 Tests: N/A (planning documents)
- 📁 Files: Created plan.md, research.md, data-model.md, contracts/openapi.yaml, quickstart.md; updated QWEN.md
- 🔁 Next prompts: Run `/sp.tasks` to break plan into testable implementation tasks
- 🧠 Reflection: All NEEDS CLARIFICATION items resolved during research phase. Constitution Check passed all 9 gates on first evaluation. Plan follows established backend patterns (repository pattern, SQLModel, JWT auth reuse, standardized error responses). Zero Spec 1–3 file modifications required.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results: N/A
- Prompt variant: N/A
- Next experiment: N/A
