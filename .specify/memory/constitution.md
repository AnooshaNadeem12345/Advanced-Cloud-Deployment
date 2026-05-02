<!--
Sync Impact Report
==================
Version change: 2.0.0 → 2.1.0 (patch — OpenRouter provider override for Phase III AI client)
Modified principles:
  - VII. AI Chatbot Architecture → updated to specify OpenRouter as the LLM provider
Added sections:
  - AI / Agent Layer → OpenRouter client configuration (AsyncOpenAI with custom base_url)
  - Environment Variables → OPENROUTER_API_KEY, OPENROUTER_MODEL (replaces OPENAI_API_KEY)
Removed sections: N/A
Templates requiring updates:
  - .specify/templates/plan-template.md ✅ reviewed — no changes needed (Constitution Check unchanged)
  - .specify/templates/spec-template.md ✅ reviewed — no changes needed
  - .specify/templates/tasks-template.md ✅ reviewed — no changes needed
Follow-up TODOs: None
-->

# Hack II Constitution

## Core Principles

### I. Independent Specifications
The system is divided into three independent specifications: (1) Backend Core API, (2) Authentication & Security Layer, (3) Frontend Application. Each specification must be independently runnable and testable before integration.

### II. Separation of Concerns
Strict separation of concerns must be enforced: Backend owns business logic and persistence. Authentication layer owns identity and token lifecycle. Frontend owns UI and API consumption.

### III. Service Communication
Services communicate strictly via REST APIs. No cross-service database access is permitted. No direct authentication service calls from backend are allowed.

### IV. Layered Backend Structure
Clear layered backend structure must be maintained: Routes → Services → Repositories → Database. No ORM queries inside route handlers. No business logic inside repositories.

### V. User Ownership Enforcement
All task operations must enforce user ownership at the service layer. Every database query must be filtered by the authenticated user ID to prevent unauthorized data access.

### VI. Structured Error Handling
Async operations must follow structured error handling. No unhandled exceptions across API boundaries. Standardized error responses only.

### VII. AI Chatbot Architecture
The AI chatbot feature (Phase III) introduces a stateless chat endpoint that routes natural-language input through an agent runner, which invokes MCP tools to interact with the task database. The flow is: Routes → Agent → MCP → Repositories → DB. The server holds zero in-memory state between requests. The LLM provider is OpenRouter (not OpenAI directly) — the OpenAI Agents SDK is configured with an `AsyncOpenAI` client using `base_url="https://openrouter.ai/api/v1"` and `OPENROUTER_API_KEY` from environment. The model is specified via `OPENROUTER_MODEL` environment variable (e.g., `anthropic/claude-3.5-sonnet` or `openrouter/auto`). Never use `openai.api_key` directly.

### VIII. MCP Tool Governance
MCP tools are the ONLY layer permitted to touch the task database for AI-driven operations. Every MCP tool invocation MUST filter by user_id to enforce cross-user isolation. MCP tools map intents to actions: add/create → add_task, list/show → list_tasks, complete/done → complete_task, delete/remove → delete_task, change/update → update_task.

### IX. Conversation Persistence
All user and assistant messages MUST be stored in the database (conversations and messages tables) on every request. Conversation history MUST be fetched from the database on every request to enable resumption after server restart. Zero cross-user data access is enforced at the repository layer.

## Technology Stack

### Backend
- Python 3.12
- FastAPI for all API surfaces
- SQLModel as ORM
- Neon Serverless PostgreSQL database
- Alembic for migrations
- No raw SQL except inside migration files

### Frontend
- Next.js 16+ (App Router)
- TypeScript with strict mode enabled
- Centralized API client layer for all backend communication

### Authentication
- Better Auth (JWT mode enabled)
- Stateless JWT verification in backend
- Shared secret via environment variable `BETTER_AUTH_SECRET`
- Token expiration required (maximum 7 days)
- No session-based or cookie-based backend validation

### AI / Agent Layer (Phase III)
- OpenAI Agents SDK — agent orchestration and runner
- OpenRouter as LLM provider — `AsyncOpenAI` client with `base_url="https://openrouter.ai/api/v1"`
- `set_default_openai_client(client)` called before any agent invocation
- Model specified via `OPENROUTER_MODEL` env var (e.g., `anthropic/claude-3.5-sonnet`)
- Official MCP SDK — Model Context Protocol server with 5 tools
- OpenAI ChatKit — frontend chat UI
- Environment variables: `OPENROUTER_API_KEY`, `OPENROUTER_MODEL`, `MCP_SERVER_URL`
- **Never** use `openai.api_key` directly — always use `AsyncOpenAI` with custom `base_url`

### New Database Models (Phase III)
- **Conversation**: id, user_id, created_at, updated_at
- **Message**: id, user_id, conversation_id, role, content, created_at

## API Design Standards

All endpoints must be RESTful and version-ready. All endpoints require a valid JWT token. Missing or invalid token returns `401 Unauthorized`. User ID mismatch between token and URL returns `403 Forbidden`. All database queries must be filtered by authenticated user ID.

### Phase III: Chat Endpoint
- `POST /api/{user_id}/chat` — stateless chat endpoint invoking agent → MCP → DB flow

## Governance

This constitution supersedes all other development practices within the project. Amendments require:
- Documentation of the proposed change
- Approval via consensus or designated authority
- Migration plan for existing code if applicable
- Version bump following semantic versioning

Compliance review is mandatory for all pull requests. Reviewers must verify adherence to principles before approval.

**Phase III Hard Rules** (never modify Specs 1–3 files; MCP tools only layer touching task DB; every MCP tool filters by user_id; fetch history from DB on every request; store every user + assistant message to DB; no raw SQL — SQLModel only; OpenRouter client init before any agent call; OPENROUTER_API_KEY from env only; never use openai.api_key directly).

**Version**: 2.1.0 | **Ratified**: 2026-03-01 | **Last Amended**: 2026-04-07
