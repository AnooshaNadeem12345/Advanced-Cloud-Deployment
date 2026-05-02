# Tasks: AI Chatbot Layer

**Input**: Design documents from `/specs/004-ai-chatbot/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Included — the spec defines measurable success criteria and the user requested test tasks.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story. All stories share the same foundational layer (models, repos, MCP server, agent, endpoint), so foundational tasks are in Phase 2 and user-story-specific tasks are thin slices on top of the shared endpoint.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/src/`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Install new dependencies and create directory structure

- [x] T001 Create directory structure: `backend/src/mcp/`, `backend/src/mcp/tools/`, `backend/src/agent/`, `backend/src/schemas/`, `frontend/src/app/chat/`
- [x] T002 [P] Add `openai-agents` and `mcp` to `backend/requirements.txt` and run `pip install`
- [x] T003 [P] Add `@openai/chatkit` to `frontend/package.json` and run `npm install`
- [x] T004 Add `OPENROUTER_API_KEY` and `OPENROUTER_MODEL` to `backend/src/core/config.py` Settings class and to `backend/.env.example`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 Create Alembic migration `002_create_conversations_and_messages_tables.py` with `conversations` table (id UUID PK, user_id UUID indexed, created_at, updated_at) and `messages` table (id UUID PK, user_id UUID indexed, conversation_id UUID FK → conversations.id indexed, role VARCHAR(20), content VARCHAR(10000), created_at)
- [x] T006 Run `alembic upgrade head` and verify both tables exist in Neon database
- [x] T007 [P] Create `Conversation` SQLModel in `backend/src/models/conversation.py` (fields: id, user_id, created_at, updated_at; `__tablename__ = "conversations"`)
- [x] T008 [P] Create `Message` SQLModel in `backend/src/models/message.py` (fields: id, user_id, conversation_id FK, role, content, created_at; `__tablename__ = "messages"`)
- [x] T009 Export new models from `backend/src/models/__init__.py` (add `Conversation`, `Message` to imports and `__all__`)
- [x] T010 [P] Create `conversation_repository.py` in `backend/src/repositories/conversation_repository.py` with `create_conversation(user_id)` and `get_conversation(conversation_id, user_id)` methods
- [x] T011 [P] Create `message_repository.py` in `backend/src/repositories/message_repository.py` with `store_message(user_id, conversation_id, role, content)` and `get_history(conversation_id, user_id)` methods
- [x] T012 Create `ChatRequest` and `ChatResponseData` Pydantic schemas in `backend/src/schemas/chat.py` (ChatRequest: conversation_id optional UUID, message str 1-2000 chars; ChatResponseData: conversation_id UUID, response str, tool_calls list of {tool, args})
- [x] T013 Update `backend/src/schemas/__init__.py` to export `ChatRequest` and `ChatResponseData`
- [x] T014 Create `backend/src/mcp/server.py` — initialize MCP server instance and provide a `get_mcp_server()` function that returns a configured server with tool registration capability
- [x] T015 Create `backend/src/agent/prompts.py` — define SYSTEM_PROMPT with intent-to-action mapping rules (add/create → add_task, list/show → list_tasks, complete/done → complete_task, delete/remove → delete_task, update/change → update_task) and behavior rules (always confirm, handle errors gracefully)
- [x] T016 Create `backend/src/agent/runner.py` — `run_agent(user_message, history, tools)` function using OpenAI Agents SDK to create agent, pass system prompt + history + tools, and return result with tool call metadata
- [x] T017 Update `backend/src/main.py` — import and include the chat router (will be created in Phase 3)

**Checkpoint**: Foundation ready — models, repos, schemas, MCP server stub, agent stub, and config all in place. User story implementation can now begin.

---

## Phase 3: User Story 1 — Natural Language Task Creation (Priority: P1) 🎯 MVP

**Goal**: User sends a natural-language "add task" message (e.g., "Add a task to review the Q2 budget") and receives confirmation. Conversation is persisted and resumable.

**Independent Test**: Send `POST /api/{user_id}/chat` with `{"message": "Add a task to review the budget"}`, verify: (a) a new task is created in the `tasks` table, (b) the response includes `conversation_id`, a confirmation message, and `tool_calls` showing `add_task` was invoked, (c) a `Conversation` record and two `Message` records (user + assistant) exist in the database.

### Tests for User Story 1

- [x] T018 [P] [US1] Write integration test in `backend/tests/test_chat_endpoint.py` for `POST /api/{user_id}/chat` — verify 200 response with conversation_id, response text, and tool_calls containing `add_task`
- [x] T019 [P] [US1] Write test in `backend/tests/test_mcp_tools.py` for `add_task(user_id, title, description?)` — verify task is created in DB with correct user_id, title, and description; verify user_id filtering prevents cross-user access

### Implementation for User Story 1

- [x] T020 [P] [US1] Create `backend/src/mcp/tools/__init__.py` — empty init file
- [x] T021 [US1] Implement `add_task` MCP tool in `backend/src/mcp/tools/add_task.py` — accepts `user_id` (str UUID), `title` (str), `description` (str, optional); reuses `TaskRepository.create()` from Spec 1; returns confirmation dict
- [x] T022 [US1] Register `add_task` tool in `backend/src/mcp/server.py` — add tool definition with JSON Schema (user_id required, title required, description optional)
- [x] T023 [US1] Implement `POST /api/{user_id}/chat` endpoint in `backend/src/api/chat.py` — step flow: validate JWT → create/fetch conversation → store user message → run agent with add_task tool → store assistant response → update conversation.updated_at → return ChatResponse; enforce `require_user_id_match("user_id")` from `api/deps.py`; return 403 on mismatch, 401 on missing token, 422 on empty message
- [x] T024 [US1] Wire chat endpoint router into `backend/src/main.py` — `app.include_router(chat_router)`
- [x] T025 [US1] Add error handling in `backend/src/api/chat.py` — catch agent errors (OpenAI unavailable), MCP tool errors, and DB errors; return standardized `APIResponse` with appropriate status codes (500 for internal, 400 for validation)
- [x] T026 [US1] Add logging to chat endpoint — log request start, tool invocation result, and response completion

**Checkpoint**: At this point, User Story 1 is fully functional — users can create tasks via natural language chat, conversation is persisted, and the agent correctly invokes the `add_task` MCP tool.

---

## Phase 4: User Story 2 — Conversational Task Listing (Priority: P2)

**Goal**: User asks "Show my tasks" or "What tasks are pending?" and receives a formatted list of their tasks with correct status.

**Independent Test**: Send `POST /api/{user_id}/chat` with `{"conversation_id": "<existing-id>", "message": "Show my pending tasks"}`, verify: (a) response contains user's tasks filtered by requested status, (b) `tool_calls` shows `list_tasks` was invoked with `status` argument, (c) no cross-user tasks are returned.

### Tests for User Story 2

- [x] T027 [P] [US2] Write test in `backend/tests/test_mcp_tools.py` for `list_tasks(user_id, status?)` — verify all tasks returned when no status filter; verify only matching tasks returned when status="pending"; verify zero cross-user leakage
- [x] T028 [P] [US2] Write integration test in `backend/tests/test_chat_endpoint.py` for list-tasks intent — send "show my tasks" message, verify `tool_calls` contains `list_tasks`, response includes task titles

### Implementation for User Story 2

- [x] T029 [US2] Implement `list_tasks` MCP tool in `backend/src/mcp/tools/list_tasks.py` — accepts `user_id` (str UUID), `status` (str, optional: "pending"|"completed"|"all"); reuses `TaskRepository.get_by_user()` from Spec 1; filters by `completed` status if provided; returns formatted task list
- [x] T030 [US2] Register `list_tasks` tool in `backend/src/mcp/server.py` — add tool definition with JSON Schema (user_id required, status optional enum)
- [x] T031 [US2] Update `agent/prompts.py` — add natural-language examples for list intent ("show my tasks", "what's pending", "list completed tasks") so the agent maps these to `list_tasks`
- [x] T032 [US2] No endpoint changes needed — the existing `POST /api/{user_id}/chat` already routes through the agent which now has access to `list_tasks`

**Checkpoint**: User Stories 1 AND 2 both work independently — users can create and list tasks via chat.

---

## Phase 5: User Story 3 — Task State Modification via Chat (Priority: P3)

**Goal**: User completes, deletes, or updates a task through natural language and the change is reflected immediately with confirmation.

**Independent Test**: Send three separate chat messages: (a) "Mark task 5 as done" → verify task.completed=true, (b) "Delete the old meeting task" → verify task removed from DB, (c) "Rename the budget review to Q3 Budget Review" → verify task.title updated. Each returns confirmation.

### Tests for User Story 3

- [x] T033 [P] [US3] Write test in `backend/tests/test_mcp_tools.py` for `complete_task(user_id, task_id)` — verify task.completed toggles to True; returns error if task not found
- [x] T034 [P] [US3] Write test in `backend/tests/test_mcp_tools.py` for `delete_task(user_id, task_id)` — verify task removed from DB; returns error if task not found or belongs to another user
- [x] T035 [P] [US3] Write test in `backend/tests/test_mcp_tools.py` for `update_task(user_id, task_id, title?, description?)` — verify specified fields updated; user_id filtering enforced
- [x] T036 [P] [US3] Write integration tests in `backend/tests/test_chat_endpoint.py` for complete/delete/update intents — send natural-language messages, verify correct tool invoked and DB state changed

### Implementation for User Story 3

- [x] T037 [US3] Implement `complete_task` MCP tool in `backend/src/mcp/tools/complete_task.py` — accepts `user_id` (str UUID), `task_id` (str UUID); reuses `TaskRepository.toggle_completion()` from Spec 1; returns confirmation
- [x] T038 [US3] Implement `delete_task` MCP tool in `backend/src/mcp/tools/delete_task.py` — accepts `user_id` (str UUID), `task_id` (str UUID); reuses `TaskRepository.delete()` from Spec 1; returns confirmation or error
- [x] T039 [US3] Implement `update_task` MCP tool in `backend/src/mcp/tools/update_task.py` — accepts `user_id` (str UUID), `task_id` (str UUID), `title` (str, optional), `description` (str, optional); reuses `TaskRepository.update()` from Spec 1 with `TaskUpdate` schema; returns confirmation
- [x] T040 [US3] Register all 3 tools (`complete_task`, `delete_task`, `update_task`) in `backend/src/mcp/server.py` with proper JSON Schema definitions
- [x] T041 [US3] Update `agent/prompts.py` — add natural-language examples for complete/delete/update intents ("mark done", "delete this", "rename to", "change title") so the agent maps these correctly
- [x] T042 [US3] No endpoint changes needed — existing chat endpoint already routes through agent with all 5 tools available

**Checkpoint**: All user stories (US1, US2, US3) are independently functional — full CRUD task management via natural language chat.

---

## Phase 6: User Story 4 — Conversation Resumption (Priority: P3)

**Goal**: After server restart or browser close, reopening the chat with the same conversation_id shows full prior history and the agent responds correctly with context.

**Independent Test**: (1) Create tasks via chat, note conversation_id. (2) Restart backend server. (3) Send a new message with the same conversation_id. (4) Verify the response references prior context (e.g., "You previously created these tasks: ...") and all Message records are intact in the database.

### Tests for User Story 4

- [x] T043 [P] [US4] Write integration test in `backend/tests/test_chat_endpoint.py` for conversation resumption — create conversation, send second message with same conversation_id, verify history is included in agent context
- [x] T044 [US4] Write test verifying `get_history(conversation_id, user_id)` returns messages in chronological order (created_at ASC) and filters by user_id

### Implementation for User Story 4

- [x] T045 [US4] Update `backend/src/api/chat.py` — ensure the history fetch step calls `message_repository.get_history(conversation_id, user_id)` and passes formatted `[{role, content}]` list to the agent runner
- [x] T046 [US4] Update `backend/src/agent/runner.py` — ensure the agent receives conversation history as context alongside the system prompt and current user message
- [x] T047 [US4] Verify `conversation.updated_at` is refreshed after each message (SQLModel `onupdate` handles this automatically — confirm in model definition)

**Checkpoint**: All 4 user stories are independently functional — full CRUD via chat with conversation persistence across server restarts.

---

## Phase 7: ChatKit Frontend UI

**Purpose**: Provide a production-quality chat interface wired to our backend endpoint

- [x] T048 Create `frontend/src/app/chat/page.tsx` — Next.js App Router page with OpenAI ChatKit component, custom `messageAdapter` that POSTs to `POST /api/{user_id}/chat` with JWT token from auth context
- [x] T049 Implement message adapter — intercepts ChatKit send, adds `Authorization: Bearer <token>` header, sends `{ conversation_id, message }`, parses `{ conversation_id, response, tool_calls }` response, stores conversation_id in localStorage for resumption
- [x] T050 Add "Chat" navigation link to existing frontend navbar/sidebar
- [x] T051 Display tool_call metadata in chat UI (e.g., small badge showing "✅ Task created" or "📋 3 tasks listed")

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T052 [P] Add `OPENAI_API_KEY` and `MCP_SERVER_URL` to `backend/.env.test` for test environment
- [x] T053 [P] Run `backend/tests/test_chat_endpoint.py`, `backend/tests/test_mcp_tools.py`, `backend/tests/test_agent_runner.py` — all tests pass
- [x] T054 Run `quickstart.md` end-to-end validation — fresh clone setup works without errors
- [x] T055 Verify constitution compliance: no Spec 1–3 files modified, all MCP tools filter by user_id, zero in-memory state, SQLModel-only DB access
- [x] T056 [P] Add docstrings and type hints to all new files

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — **BLOCKS all user stories**
- **User Stories (Phases 3–6)**: All depend on Foundational phase completion
  - US1 (P1) → US2 (P2) → US3 (P3) → US4 (P3) — sequential recommended order
  - US2, US3, US4 require no new endpoint code — only new MCP tools and agent prompt updates
- **Frontend UI (Phase 7)**: Depends on chat endpoint (US1/Phase 3) being functional
- **Polish (Phase 8)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) — no dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational + US1 (reuses same endpoint, adds `list_tasks` tool)
- **User Story 3 (P3)**: Can start after Foundational + US1 (reuses same endpoint, adds 3 MCP tools)
- **User Story 4 (P3)**: Can start after Foundational + US1 (depends on history fetch in endpoint — already built in US1)

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before repositories
- Repositories before MCP tools
- MCP tools before agent integration
- Agent integration before endpoint
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel (T002, T003)
- All Foundational tasks marked [P] can run in parallel (T007+T008+T010+T011+T012)
- Once Foundational phase completes, US1 can begin — US2/US3/US4 are additive (no endpoint changes needed)
- Within US3: T037, T038, T039 (3 MCP tools in different files) can run in parallel
- All tests for a user story marked [P] can run in parallel
- Frontend Phase 7 can start once US1 endpoint is working

---

## Parallel Example: User Story 3

```bash
# Launch all 3 MCP tools together (different files, no dependencies):
Task: "Implement complete_task MCP tool in backend/src/mcp/tools/complete_task.py"
Task: "Implement delete_task MCP tool in backend/src/mcp/tools/delete_task.py"
Task: "Implement update_task MCP tool in backend/src/mcp/tools/update_task.py"

# Launch all 3 MCP tool tests together:
Task: "Write test for complete_task in backend/tests/test_mcp_tools.py"
Task: "Write test for delete_task in backend/tests/test_mcp_tools.py"
Task: "Write test for update_task in backend/tests/test_mcp_tools.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001–T004)
2. Complete Phase 2: Foundational (T005–T017) — **CRITICAL — blocks all stories**
3. Complete Phase 3: User Story 1 (T018–T026)
4. **STOP and VALIDATE**: Send "Add a task to buy groceries" → verify task created, conversation persisted
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 (add_task) → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 (list_tasks) → Test independently → Deploy/Demo
4. Add User Story 3 (complete/delete/update) → Test independently → Deploy/Demo
5. Add User Story 4 (conversation resumption) → Test independently → Deploy/Demo
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (add_task tool + endpoint)
   - Developer B: User Story 2 (list_tasks tool + agent prompt)
   - Developer C: User Story 3 (complete/delete/update tools)
3. Stories complete and integrate independently
4. Developer D: Frontend ChatKit UI (Phase 7) once US1 endpoint works

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- **Hard rule**: Never modify files in Specs 1–3 (`backend/src/api/routes.py`, `backend/src/services/task_service.py`, `backend/src/repositories/task_repository.py`, `backend/src/models/task.py`, etc.)
- **Hard rule**: MCP tools are the ONLY layer touching task DB for AI operations
- **Hard rule**: Every MCP tool MUST filter by user_id
- **Hard rule**: Zero in-memory state — fetch history from DB on every request
