---
id: 3
title: Create Task API Implementation Tasks
stage: tasks
date: 2026-03-01
surface: agent
model: qwen-code
feature: task-api
branch: 001-task-api
user: Admin
command: /sp.tasks
labels: ["tasks", "task-api", "implementation"]
links:
  spec: specs/001-task-api/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-task-api/tasks.md
tests:
  - N/A
---

## Prompt

/sp.tasks # sp.plan — Spec 1: Backend Core API

## 1. Setup
- Initialize FastAPI project
- Configure Neon DB connection
- Setup SQLModel + Alembic
- Enable linting & type checking

---

## 2. Models
- Define Task model
- Add ownership (user_id)
- Create migration
- Write model tests (TDD)

---

## 3. Repository Layer
Implement:
- create_task
- get_tasks_by_user
- get_task_by_id
- update_task
- delete_task
- toggle_completion

Rules:
- DB access only
- Filter by user_id always

Write unit tests first.

---

## 4. Service Layer
- Enforce ownership
- Validate input
- Standardize errors
- Write service tests before implementation

---

## 5. JWT Middleware
- Extract Bearer token
- Verify signature + expiry
- Inject user into request
- Return 401 on failure

Test:
- Valid token
- Expired token
- Invalid signature

---

## 6. Routes
- Implement all endpoints
- Call service layer only
- Enforce user_id match
- Add integration tests

---

## 7. Final Hardening
- Add audit logging
- Enforce response format
- Verify ≥ 80% coverage

## Response snapshot

Created tasks.md at `specs/001-task-api/tasks.md` with 46 tasks organized by user story:

**Phase 1 - Setup (4 tasks)**:
- Project structure initialization
- Python dependencies (FastAPI, SQLModel, PyJWT, pytest, etc.)
- pytest.ini configuration
- .env.example setup

**Phase 2 - Foundational (7 tasks)**:
- Core configuration (config.py, security.py, database.py)
- JWT verification and dependency injection (deps.py)
- SQLModel base setup
- Alembic configuration
- Common API response schema

**Phase 3 - User Story 1: CRUD (13 tasks)**:
- Task model and Pydantic schemas
- Database migration
- TaskRepository with user_id filtering
- TaskService with business logic
- 6 API endpoints (POST, GET list, GET single, PUT, DELETE)
- Validation and error handling
- FastAPI app initialization

**Phase 4 - User Story 2: Completion Toggle (5 tasks)**:
- Repository toggle method
- Service layer completion logic
- PATCH /complete endpoint
- Integration tests

**Phase 5 - User Story 3: Security (7 tasks)**:
- JWT middleware with signature verification
- User ID mismatch detection (403)
- Invalid token handling (401)
- Security tests
- Audit logging

**Phase 6 - Polish (10 tasks)**:
- Documentation, docstrings, .gitignore
- Unit/integration/contract tests
- Coverage verification (≥80%)
- Health check endpoint
- Quickstart validation

**Parallel Opportunities Identified**:
- Setup tasks T003, T004
- Foundational tasks T005-T011 (most can run in parallel)
- User stories can proceed in parallel after Phase 2
- Models within each story can run in parallel

**MVP Scope**: Phase 1 + Phase 2 + Phase 3 (User Story 1 only) = 24 tasks

## Outcome

- ✅ Impact: Complete task breakdown created for Task Management REST API with 46 tasks organized by user story for independent implementation
- 🧪 Tests: Optional test tasks included (unit, integration, contract)
- 📁 Files: Created specs/001-task-api/tasks.md
- 🔁 Next prompts: Run `/sp.implement` to start implementation, or begin manual implementation following tasks.md
- 🧠 Reflection: Tasks organized by user story enable MVP-first delivery and parallel team execution

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results: N/A
- Prompt variant: N/A
- Next experiment: N/A
