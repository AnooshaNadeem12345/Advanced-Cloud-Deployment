---
id: 5
title: Generate AI Chatbot Implementation Tasks
stage: tasks
date: 2026-04-07
surface: agent
model: qwen-code
feature: 004-ai-chatbot
branch: 004-ai-chatbot
user: Admin
command: /sp.tasks
labels: ["tasks", "ai-chatbot", "mcp", "phase-iii", "implementation", "checklist"]
links:
  spec: specs/004-ai-chatbot/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/004-ai-chatbot/tasks.md
tests:
  - backend/tests/test_chat_endpoint.py (planned)
  - backend/tests/test_mcp_tools.py (planned)
  - backend/tests/test_agent_runner.py (planned)
---

## Prompt

/sp.tasks ## Context Spec 4 (AI Chatbot) plan complete. Break into atomic tasks. ## Tasks ### T1 — Migrations - Create conversations table - Create messages table - Run + verify Alembic migrations ### T2 — Repositories - conversation_repository.py - create_conversation() - get_conversation() - message_repository.py - store_message() - get_history(conversation_id) ### T3 — MCP Server - mcp/server.py — init MCP server - Register all 5 tools - Connect to Neon DB ### T4 — MCP Tools - add_task(user_id, title, description?) - list_tasks(user_id, status?) - complete_task(user_id, task_id) - delete_task(user_id, task_id) - update_task(user_id, task_id, title?, description?) ### T5 — Agent - agent/prompts.py — system prompt + behavior rules - agent/runner.py — OpenAI Agents SDK + MCP wiring ### T6 — Chat Endpoint - api/chat.py - POST /api/{user_id}/chat - Fetch history → run agent → persist → return - Returns: conversation_id, response, tool_calls ### T7 — ChatKit UI - Install + configure OpenAI ChatKit - Wire to POST /api/{user_id}/chat - Display tool_calls in UI ### T8 — Tests - MCP tools → correct DB operations - Agent → correct tool invoked per intent - Chat endpoint → stateless cycle works - Conversation resumes after restart - Wrong user → 403 ## Rules - MCP tools only layer touching task DB - Every tool filters by user_id - No in-memory state - MVP: T1 + T2 + T3 + T4 + T5 + T6 ## Deliverable - tasks.md with dependencies + MVP scope marked

## Response snapshot

Generated `tasks.md` with 56 actionable, dependency-ordered tasks organized into 8 phases:

**Phase 1: Setup (4 tasks)** — Directory structure, dependency install, config additions
**Phase 2: Foundational (13 tasks)** — Alembic migration, Conversation/Message models, repos, schemas, MCP server stub, agent stub, main.py router registration
**Phase 3: US1 — Task Creation via Chat (9 tasks)** — add_task MCP tool, chat endpoint implementation, error handling, integration tests
**Phase 4: US2 — Task Listing via Chat (6 tasks)** — list_tasks MCP tool, agent prompt updates, integration tests
**Phase 5: US3 — Task Modification via Chat (10 tasks)** — complete/delete/update MCP tools, agent prompt updates, integration tests
**Phase 6: US4 — Conversation Resumption (5 tasks)** — History fetch verification, agent context wiring, resumption tests
**Phase 7: Frontend UI (4 tasks)** — ChatKit page, message adapter, nav link, tool_call display
**Phase 8: Polish (5 tasks)** — Test env config, test execution, quickstart validation, constitution compliance, docstrings

Total: 56 tasks. MVP scope (Phases 1+2+3 = 26 tasks) delivers full natural-language task creation with conversation persistence. Parallel opportunities identified in Setup (T002/T003), Foundational models/repos (T007/T008/T010/T011/T012), US3 tools (T037/T038/T039), and all test tasks.

All tasks follow strict checklist format: `- [ ] T[ID] [P?] [Story?] Description with file path`. Zero spec 1–3 file modifications. All MCP tools filter by user_id. Zero in-memory state enforced.

## Outcome

- ✅ Impact: Complete, executable task list ready for implementation — each task specific enough for an LLM to complete without additional context
- 🧪 Tests: 9 test tasks planned across US1, US2, US3, US4 covering MCP tools, chat endpoint, and conversation resumption
- 📁 Files: Created `specs/004-ai-chatbot/tasks.md`
- 🔁 Next prompts: Begin implementation with `/sp.implement` starting from Phase 1, or run individual tasks
- 🧠 Reflection: Task count (56) reflects complexity of 4-layer architecture (endpoint → agent → MCP → repos → DB). Most user stories after US1 are additive — they only need new MCP tools and agent prompt updates, no endpoint changes. This makes incremental delivery very clean.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results: N/A
- Prompt variant: N/A
- Next experiment: N/A
