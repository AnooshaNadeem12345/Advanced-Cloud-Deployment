# Feature Specification: AI Chatbot Layer

**Feature Branch**: `004-ai-chatbot`
**Created**: 2026-04-07
**Status**: Draft
**Input**: User description: Conversational task management via natural language. ChatKit UI → FastAPI Chat Endpoint → OpenAI Agent → MCP Tools → Neon DB.

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Natural Language Task Creation (Priority: P1)

A user opens the chat interface, types a natural-language request such as "Add a task to review the Q2 budget report by Friday," and receives confirmation that the task was created. The conversation is saved so the user can refer back to it later.

**Why this priority**: Task creation is the most frequent action in a todo app; enabling it through conversation is the core value proposition of this feature.

**Independent Test**: Can be fully tested by sending a natural-language "add task" message to the chat endpoint and verifying the task appears in the database and the response confirms creation.

**Acceptance Scenarios**:

1. **Given** the user has an existing account and is authenticated, **When** the user sends a message like "Add a task to review the Q2 budget report," **Then** the system creates a new task, returns a confirmation message, and persists the conversation.
2. **Given** the user is in an ongoing conversation, **When** the user sends another "create task" request, **Then** the system creates a second task within the same conversation and returns confirmation.

---

### User Story 2 — Conversational Task Listing (Priority: P2)

A user asks the chatbot to show their tasks, optionally filtered by status (e.g., "What tasks are still pending?"), and receives a formatted list of their tasks.

**Why this priority**: Users need visibility into their task list to decide what to act on next; listing is the second most common operation.

**Independent Test**: Can be fully tested by sending a "list tasks" message and verifying the response contains the user's tasks with correct status information.

**Acceptance Scenarios**:

1. **Given** the user has at least one task, **When** the user asks "Show my tasks" or "List tasks," **Then** the system returns all tasks belonging to that user.
2. **Given** the user has tasks in multiple states, **When** the user asks "What tasks are still pending?" **Then** the system returns only tasks matching the requested status filter.

---

### User Story 3 — Task State Modification via Chat (Priority: P3)

A user completes, deletes, or updates a task through natural language (e.g., "Mark the budget review as done," "Delete the old meeting note task," "Rename the report deadline to next Monday"), and the change is reflected immediately.

**Why this priority**: Completes the full CRUD lifecycle through conversation, enabling users to manage tasks end-to-end without leaving the chat.

**Independent Test**: Can be fully tested by sending a modify-task message and verifying the task state changes in the database and the response confirms the update.

**Acceptance Scenarios**:

1. **Given** the user has a task, **When** the user says "Done with the budget review" or "Complete task 5," **Then** the system marks that task as completed and confirms the change.
2. **Given** the user has a task, **When** the user says "Delete the old meeting note task," **Then** the system removes that task and confirms deletion.
3. **Given** the user has a task, **When** the user says "Update the budget review title to Q3 Budget Review," **Then** the system updates the task fields and confirms the change.

---

### User Story 4 — Conversation Resumption (Priority: P3)

A user closes the browser or the server restarts, then reopens the chat and sees their previous conversation history, allowing them to continue where they left off.

**Why this priority**: Ensures reliability and trust — users must know their conversations and task history persist across sessions.

**Independent Test**: Can be fully tested by creating tasks via chat, restarting the server, reopening the chat with the same conversation_id, and verifying prior messages are visible.

**Acceptance Scenarios**:

1. **Given** the user had a previous conversation, **When** the user reopens the chat with the same conversation_id, **Then** the full message history is loaded from the database.
2. **Given** the user's server has restarted, **When** the user sends a new message in an existing conversation, **Then** the system fetches prior history from the database and responds correctly.

---

### Edge Cases

- **Ambiguous intent**: User sends a message that could match multiple MCP tools (e.g., "Remove" could mean delete or complete). The agent asks for clarification before acting.
- **Task not found**: User references a task that does not exist or belongs to another user. The system returns a user-friendly error without exposing internal IDs.
- **Empty conversation history**: User starts a fresh conversation with no conversation_id. The system creates a new conversation automatically.
- **Cross-user data access attempt**: A user attempts to reference another user's task. The system denies the operation and returns an authorization error.
- **AI service unavailable**: The OpenAI agent endpoint is unreachable. The system returns a graceful error message without partial state changes.
- **Malformed or empty message**: User sends an empty message or non-text content. The system rejects with a validation error.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a stateless chat endpoint that accepts a user message and an optional conversation_id, and returns a conversation_id, assistant response, and list of tool calls executed.
- **FR-002**: System MUST fetch the full conversation history from the database on every request when a conversation_id is provided, ensuring zero in-memory state between requests.
- **FR-003**: System MUST store every user message and every assistant response in the database, associated with the correct conversation and user.
- **FR-004**: System MUST route natural-language input through an AI agent that selects and invokes the appropriate MCP tool based on user intent.
- **FR-005**: MCP tools MUST include: add_task, list_tasks, complete_task, delete_task, update_task — each accepting user_id as a mandatory parameter.
- **FR-006**: Every MCP tool invocation MUST filter results and mutations by the authenticated user_id to prevent cross-user data access.
- **FR-007**: System MUST map natural-language intents to MCP tools: add/create/remember → add_task; list/show/what → list_tasks; done/complete → complete_task; delete/remove/cancel → delete_task; change/update/rename → update_task.
- **FR-008**: System MUST create a new Conversation record when a chat request arrives without a conversation_id, and return the new ID to the client.
- **FR-009**: System MUST reuse existing JWT authentication from Spec 2; no new authentication logic is introduced.
- **FR-010**: System MUST use SQLModel for all database operations; no raw SQL is permitted outside migration files.
- **FR-011**: System MUST NOT modify any files belonging to Specs 1–3 (001-task-api, 001-frontend-task-app, 001-integration-deployment).
- **FR-012**: MCP tools MUST be the only layer that directly interacts with the task database for AI-driven operations; the agent runner invokes tools but does not query the database directly.
- **FR-013**: System MUST handle errors from the AI agent and MCP tools gracefully, returning user-friendly error messages without exposing stack traces or internal details.
- **FR-014**: System MUST support optional status filtering on task listing (e.g., pending, completed, all).
- **FR-015**: System MUST enforce that the user_id in the authenticated token matches the user_id in the URL path; mismatch returns 403 Forbidden.

### Assumptions

- **A-001**: Users already have tasks in the database from Specs 1–3; the MCP tools operate on the existing task table schema.
- **A-002**: Conversation history is retained indefinitely unless explicitly deleted; no automated retention policy is required at this stage.
- **A-003**: The OpenAI Agents SDK is available and configured with a valid API key.
- **A-004**: Users interact with the chat endpoint through the OpenAI ChatKit frontend; direct API consumers are also supported.

### Key Entities

- **Conversation**: Represents a chat session between a user and the AI assistant. Contains a unique ID, the owning user_id, creation timestamp, and last-updated timestamp. One user can have multiple conversations.
- **Message**: Represents a single exchange (user or assistant) within a conversation. Contains a unique ID, the owning user_id, the associated conversation_id, role (user or assistant), text content, and creation timestamp. Each message belongs to exactly one conversation.
- **Task** (existing entity from Spec 1): The MCP tools read and mutate task records. Tasks are not modified in schema; only accessed via MCP tools with user_id filtering.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can create a task by sending a natural-language message and receive confirmation within 5 seconds, 95% of the time.
- **SC-002**: Users can retrieve a complete list of their tasks via chat with response accuracy of 100% (no missing or cross-user tasks returned).
- **SC-003**: Conversations resume correctly after server restart — 100% of prior messages are visible when reopening with the same conversation_id.
- **SC-004**: Zero cross-user data access incidents — no user can view, modify, or delete another user's tasks or conversations through the chat interface.
- **SC-005**: The server holds zero in-memory state between requests — verified by restarting the server mid-conversation and confirming full history recovery from the database.
- **SC-006**: Natural-language intent mapping achieves 90%+ correct tool selection — users rarely need to rephrase their request for the system to understand the intended action.
