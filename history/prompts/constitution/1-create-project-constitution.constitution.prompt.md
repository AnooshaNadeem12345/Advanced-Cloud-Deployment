---
id: 1
title: Create Project Constitution
stage: constitution
date: 2026-03-01
surface: agent
model: qwen-code
feature: none
branch: main
user: Admin
command: /sp.constitution
labels: ["constitution", "architecture", "principles"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - N/A
---

## Prompt

/sp.constitution 
## Architecture Principles

- The system is divided into three independent specifications:
  1. Backend Core API
  2. Authentication & Security Layer
  3. Frontend Application

- Each specification must be independently runnable and testable before integration.

- Strict separation of concerns:
  - Backend owns business logic and persistence.
  - Authentication layer owns identity and token lifecycle.
  - Frontend owns UI and API consumption.

- Services communicate strictly via REST APIs.
  - No cross-service database access.
  - No direct authentication service calls from backend.

- Clear layered backend structure:
  - Routes → Services → Repositories → Database
  - No ORM queries inside route handlers.
  - No business logic inside repositories.

- All task operations must enforce user ownership at the service layer.

- Async operations must follow structured error handling.
  - No unhandled exceptions across API boundaries.
  - Standardized error responses only.

---

## Technology Constraints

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

---

## API Design Standards

- All endpoints must be RESTful and version-ready.
- All endpoints require a valid JWT token.
- Missing or invalid token → `401 Unauthorized`
- User ID mismatch between token and URL → `403 Forbidden`
- All database queries must be filtered by authenticated user ID.

## Response snapshot

Created project constitution at `.specify/memory/constitution.md` with:

- 6 Core Principles: Independent Specifications, Separation of Concerns, Service Communication, Layered Backend Structure, User Ownership Enforcement, Structured Error Handling
- Technology Stack sections: Backend (Python 3.12, FastAPI, SQLModel, Neon PostgreSQL), Frontend (Next.js 16+, TypeScript), Authentication (Better Auth, JWT)
- API Design Standards: RESTful endpoints, JWT authentication, standardized error codes (401, 403)
- Governance section with amendment procedures and compliance review requirements
- Version: 1.0.0 (initial), Ratified: 2026-03-01, Last Amended: 2026-03-01
- Sync Impact Report added as HTML comment at top of file

## Outcome

- ✅ Impact: Initial constitution created establishing architectural principles, technology constraints, and API design standards for the Hack II project
- 🧪 Tests: N/A (constitution document)
- 📁 Files: Created `.specify/memory/constitution.md`
- 🔁 Next prompts: Review templates for constitution alignment, begin feature specification with `/sp.specify`
- 🧠 Reflection: Template had 6 principle slots; user input mapped naturally to 6 principles plus technology stack and API standards sections

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results: N/A
- Prompt variant: N/A
- Next experiment: N/A
