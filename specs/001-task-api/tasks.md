# Tasks: Task Management REST API

**Input**: Design documents from `/specs/001-task-api/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Tests are OPTIONAL - only include them if explicitly requested in the feature specification or if user requests TDD approach.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend API**: `backend/src/`, `backend/tests/`
- Paths follow the structure defined in plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create backend directory structure: backend/src/{api,models,services,repositories,schemas,core}, backend/tests/{unit,integration,contract}, backend/alembic/versions
- [x] T002 Initialize Python project with requirements.txt (fastapi, uvicorn, sqlmodel, psycopg2-binary, pyjwt, python-dotenv, pytest, pytest-asyncio, httpx, alembic)
- [x] T003 [P] Create pytest.ini with test paths and pythonpath configuration
- [x] T004 [P] Create .env.example with DATABASE_URL, BETTER_AUTH_SECRET, BETTER_AUTH_URL, ENVIRONMENT, DEBUG

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 [P] Create backend/src/core/config.py with environment variable loading and validation using pydantic-settings
- [x] T006 [P] Create backend/src/core/security.py with JWT verification functions (decode, validate expiry, extract user_id)
- [x] T007 [P] Create backend/src/api/deps.py with FastAPI dependency for JWT token extraction and user context injection
- [x] T008 Create backend/src/models/__init__.py and import SQLModel base
- [x] T009 [P] Setup Alembic: create alembic.ini, alembic/env.py with SQLModel integration
- [x] T010 [P] Create backend/src/schemas/common.py with APIResponse generic schema (success, data, error fields)
- [x] T011 Create database connection setup in backend/src/core/database.py with engine and session factory

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Create and Manage Tasks (Priority: P1) 🎯 MVP

**Goal**: Implement full CRUD operations for tasks (create, read, update, delete) with user ownership enforcement

**Independent Test**: A user can authenticate, create a task with a title, retrieve their task list, update task details, and delete tasks. All operations are isolated to the authenticated user's data only.

### Implementation for User Story 1

- [x] T012 [P] [US1] Create Task SQLModel in backend/src/models/task.py with id, user_id, title, description, completed, created_at, updated_at fields
- [x] T013 [P] [US1] Create Pydantic schemas in backend/src/schemas/tasks.py: TaskCreate, TaskUpdate, TaskResponse
- [x] T014 [US1] Create Alembic migration for tasks table in backend/alembic/versions/001_create_tasks_table.py
- [x] T015 [P] [US1] Create TaskRepository in backend/src/repositories/task_repository.py with create, get_by_user, get_by_id methods (all filter by user_id)
- [x] T016 [US1] Create TaskService in backend/src/services/task_service.py with create_task, get_tasks, get_task business logic
- [x] T017 [P] [US1] Create API routes in backend/src/api/routes.py: POST /api/{user_id}/tasks, GET /api/{user_id}/tasks
- [x] T018 [US1] Add validation for title (non-empty, max 200 chars) in task_service.py create_task method
- [x] T019 [US1] Implement standardized error responses using APIResponse schema in all route handlers
- [x] T020 [P] [US1] Add GET /api/{user_id}/tasks/{id} endpoint in backend/src/api/routes.py
- [x] T021 [US1] Add PUT /api/{user_id}/tasks/{id} endpoint in backend/src/api/routes.py with service layer update logic
- [x] T022 [US1] Add DELETE /api/{user_id}/tasks/{id} endpoint in backend/src/api/routes.py
- [x] T023 [US1] Add 404 handling for non-existent tasks in all get/update/delete operations
- [x] T024 [US1] Create backend/src/main.py with FastAPI app initialization and route inclusion

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently - users can create, list, get, update, and delete tasks

---

## Phase 4: User Story 2 - Toggle Task Completion (Priority: P2)

**Goal**: Enable users to mark tasks as complete or incomplete to track progress

**Independent Test**: A user can toggle any of their tasks between completed and not-completed states, and the completion status persists across requests.

### Implementation for User Story 2

- [x] T025 [P] [US2] Add toggle_completion method to TaskRepository in backend/src/repositories/task_repository.py
- [x] T026 [US2] Add toggle_task_completion method to TaskService in backend/src/services/task_service.py with ownership validation
- [x] T027 [US2] Add PATCH /api/{user_id}/tasks/{id}/complete endpoint in backend/src/api/routes.py
- [x] T028 [US2] Add completed field to TaskUpdate schema in backend/src/schemas/tasks.py (if not already present)
- [x] T029 [US2] Add integration test for completion toggle in backend/tests/integration/test_routes.py

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently - full CRUD plus completion toggle

---

## Phase 5: User Story 3 - Secure User Isolation (Priority: P3)

**Goal**: Enforce strict user isolation with JWT verification and user_id matching on all endpoints

**Independent Test**: A user with a valid JWT token cannot access, view, modify, or delete tasks belonging to another user, regardless of the endpoint or method used.

### Implementation for User Story 3

- [x] T030 [P] [US3] Add JWT validation middleware in backend/src/api/deps.py with signature verification using BETTER_AUTH_SECRET
- [x] T031 [US3] Add user_id mismatch detection in deps.py: compare token user_id with URL user_id parameter
- [x] T032 [US3] Return 401 Unauthorized for missing/invalid tokens in all protected endpoints
- [x] T033 [US3] Return 403 Forbidden for user_id mismatch in all endpoints
- [x] T034 [P] [US3] Add security tests in backend/tests/integration/test_routes.py: test_invalid_token, test_expired_token, test_user_id_mismatch
- [x] T035 [US3] Verify all repository queries enforce user_id filtering (audit task_repository.py)
- [x] T036 [US3] Add audit logging for security events in backend/src/core/security.py (failed auth attempts, user_id mismatches)

**Checkpoint**: All user stories should now be independently functional with full security enforcement

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T037 [P] Create backend/README.md with setup instructions from quickstart.md
- [x] T038 Add comprehensive docstrings to all service and repository methods
- [x] T039 [P] Create backend/.gitignore with __pycache__, *.pyc, .env, venv/, .pytest_cache/
- [x] T040 [P] Add unit tests for repositories in backend/tests/unit/test_repositories.py
- [x] T041 [P] Add unit tests for services in backend/tests/unit/test_services.py
- [x] T042 [P] Add contract tests in backend/tests/contract/test_api_contract.py (verify OpenAPI compliance)
- [x] T043 Run pytest with --cov=src --cov-report=html and verify ≥ 80% coverage
- [x] T044 [P] Add health check endpoint GET /health in backend/src/api/routes.py
- [x] T045 Verify response format consistency across all endpoints (success/data/error structure)
- [x] T046 Run quickstart.md validation: follow guide from scratch and document any issues

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Independent of US1, uses same Task model
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Security layer that wraps all stories

### Within Each User Story

- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel (T003, T004)
- All Foundational tasks marked [P] can run in parallel (T005, T006, T007, T009, T010)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all models and schemas for User Story 1 together:
Task: "Create Task SQLModel in backend/src/models/task.py"
Task: "Create Pydantic schemas in backend/src/schemas/tasks.py"

# Launch repository and routes in parallel after models complete:
Task: "Create TaskRepository in backend/src/repositories/task_repository.py"
Task: "Create API routes in backend/src/api/routes.py: POST, GET endpoints"
```

---

## Parallel Example: User Story 3 (Security)

```bash
# Security tasks can run in parallel with US1 and US2 implementation:
Task: "Add JWT validation middleware in backend/src/api/deps.py"
Task: "Add security tests in backend/tests/integration/test_routes.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently (create, list, get, update, delete)
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP: CRUD operations)
3. Add User Story 2 → Test independently → Deploy/Demo (completion tracking)
4. Add User Story 3 → Test independently → Deploy/Demo (security hardening)
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (CRUD endpoints)
   - Developer B: User Story 2 (completion toggle) + User Story 3 (security)
3. Stories complete and integrate independently

---

## Task Summary

| Phase | Description | Task Count |
|-------|-------------|------------|
| Phase 1 | Setup | 4 tasks |
| Phase 2 | Foundational | 7 tasks |
| Phase 3 | User Story 1 (CRUD) | 13 tasks |
| Phase 4 | User Story 2 (Completion) | 5 tasks |
| Phase 5 | User Story 3 (Security) | 7 tasks |
| Phase 6 | Polish | 10 tasks |
| **Total** | | **46 tasks** |

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- All database queries MUST filter by user_id (constitution Principle V)
- Standardized error response format: { success, data, error }
