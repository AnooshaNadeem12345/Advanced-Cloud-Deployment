# Tasks: Integration & Deployment

**Input**: Design documents from `/specs/001-integration-deployment/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/, env-mapping.md, deployment.md

**Tests**: Manual smoke tests included (automated tests deferred per research.md decision)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task serves (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/`, `frontend/` at repository root
- Backend: `backend/src/`, `backend/tests/`, `backend/.env`
- Frontend: `frontend/src/`, `frontend/.env.local`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and environment preparation

**Independent Test**: All services can be started locally without errors

- [x] T001 Verify repository structure has backend/ and frontend/ directories
- [x] T002 [P] Create backend/.env.example with placeholder values in backend/.env.example
- [x] T003 [P] Create frontend/.env.example with placeholder values in frontend/.env.example
- [x] T004 [P] Verify backend/requirements.txt includes all dependencies
- [x] T005 [P] Verify frontend/package.json includes all dependencies

**Status**: ✅ COMPLETE - All setup tasks verified

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T006 Provision Neon PostgreSQL database (create project at console.neon.tech)
- [ ] T007 Create auth schema in Neon database (run: CREATE SCHEMA IF NOT EXISTS auth;)
- [ ] T008 Create tasks schema in Neon database (run: CREATE SCHEMA IF NOT EXISTS tasks;)
- [ ] T009 Generate BETTER_AUTH_SECRET using openssl rand -hex 32 (store securely, never commit)
- [ ] T010 [P] Run Alembic migration for tasks schema (cd backend && alembic upgrade head)
- [ ] T011 [P] Verify Better Auth auto-creates auth tables on first Next.js startup
- [x] T012 [P] Configure backend/.env with DATABASE_URL (tasks schema), BETTER_AUTH_SECRET, FRONTEND_URL
- [x] T013 [P] Configure frontend/.env.local with DATABASE_URL (auth schema), BETTER_AUTH_SECRET, BETTER_AUTH_URL, NEXT_PUBLIC_API_URL

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel
**Status**: ⚠️ IN PROGRESS - .env.example files updated, actual .env files need user configuration

---

## Phase 3: User Story 1 - Local Development Environment (Priority: P1) 🎯 MVP

**Goal**: Developer can set up and run all services locally with complete documentation

**Independent Test**: Follow quickstart.md and verify all services start successfully and communicate properly

### Implementation for User Story 1

- [ ] T014 [US1] Add FastAPI CORS middleware in backend/src/main.py (allow localhost:3000)
- [ ] T015 [US1] Configure CORS to allow Authorization and Content-Type headers in backend/src/main.py
- [ ] T016 [US1] Create health check endpoint GET /health in backend/src/api/health.py
- [ ] T017 [US1] Verify frontend can connect to backend at http://localhost:8000 in frontend/src/lib/api-client.ts
- [ ] T018 [US1] Verify Better Auth connects to Neon (auth schema) on startup in frontend/src/lib/auth-client.ts
- [ ] T019 [US1] Test local setup: start backend (uvicorn) and frontend (npm run dev) successfully
- [ ] T020 [US1] Verify health check returns 200 OK for both services
- [ ] T021 [US1] Create quickstart.md with local development setup instructions in specs/001-integration-deployment/quickstart.md
- [ ] T022 [US1] Document all environment variables in env-mapping.md in specs/001-integration-deployment/env-mapping.md

**Checkpoint**: User Story 1 complete - local development environment fully functional

---

## Phase 4: User Story 2 - User Authentication (Priority: P1) 🎯 MVP

**Goal**: Users can sign up, sign in, and maintain authenticated sessions

**Independent Test**: Navigate to signup, create account, login, verify session persists across page refresh

### Implementation for User Story 2

- [ ] T023 [US2] Verify Better Auth signup endpoint POST /api/auth/sign-up works in frontend/src/app/api/auth/sign-up/route.ts
- [ ] T024 [US2] Verify Better Auth signin endpoint POST /api/auth/sign-in works in frontend/src/app/api/auth/sign-in/route.ts
- [ ] T025 [US2] Configure BETTER_AUTH_URL to point to Next.js base URL in frontend/.env.local
- [ ] T026 [US2] Verify JWT token returned on successful authentication
- [ ] T027 [US2] Implement session persistence using useSession() hook in frontend/src/components/auth-provider.tsx
- [ ] T028 [US2] Add middleware to protect /tasks route in frontend/src/middleware.ts
- [ ] T029 [US2] Verify session persists across page refresh (localStorage/cookies)
- [ ] T030 [US2] Test authentication flow: signup → signin → session persistence
- [ ] T031 [US2] Verify unauthenticated users redirected to login when accessing /tasks

**Checkpoint**: User Story 2 complete - authentication fully functional independently

---

## Phase 5: User Story 3 - Task Management (Priority: P2) 🎯 MVP

**Goal**: Authenticated users can create, view, update, and delete tasks

**Independent Test**: Login, create task, view task list, verify task appears, update, delete

### Implementation for User Story 3

- [ ] T032 [US3] Verify backend task endpoints exist: GET/POST/PATCH/DELETE /api/{user_id}/tasks in backend/src/api/tasks.py
- [ ] T033 [US3] Configure frontend api-client.ts to use NEXT_PUBLIC_API_URL in frontend/src/lib/api-client.ts
- [ ] T034 [US3] Implement Bearer token authorization header on all API requests in frontend/src/lib/api-client.ts
- [ ] T035 [US3] Create task form component in frontend/src/components/task-form.tsx
- [ ] T036 [US3] Create task list component in frontend/src/components/task-list.tsx
- [ ] T037 [US3] Implement create task: POST /api/{user_id}/tasks with title/description in frontend/src/lib/api-client.ts
- [ ] T038 [US3] Implement fetch tasks: GET /api/{user_id}/tasks in frontend/src/lib/api-client.ts
- [ ] T039 [US3] Implement update task: PATCH /api/{user_id}/tasks/{id} in frontend/src/lib/api-client.ts
- [ ] T040 [US3] Implement delete task: DELETE /api/{user_id}/tasks/{id} in frontend/src/lib/api-client.ts
- [ ] T041 [US3] Implement toggle completion: PATCH /api/{user_id}/tasks/{id}/complete in frontend/src/lib/api-client.ts
- [ ] T042 [US3] Verify user isolation: cannot access other users' tasks (403 Forbidden)
- [ ] T043 [US3] Test full task CRUD flow: create → read → update → delete

**Checkpoint**: User Story 3 complete - task management fully functional independently

---

## Phase 6: User Story 4 - Production Deployment (Priority: P2)

**Goal**: Both services deployed to production with complete documentation

**Independent Test**: Follow deployment.md and verify both services accessible at production URLs with health checks passing

### Implementation for User Story 4

- [ ] T044 [US4] Deploy FastAPI backend to Railway (deploy from GitHub, set root to backend/)
- [ ] T045 [US4] Configure Railway environment variables: BETTER_AUTH_SECRET, DATABASE_URL (tasks), FRONTEND_URL, PORT
- [ ] T046 [US4] Verify backend health check at https://<railway-url>/health returns 200 OK
- [ ] T047 [US4] Deploy Next.js frontend to Vercel (import GitHub repo, set root to frontend/)
- [ ] T048 [US4] Configure Vercel environment variables: BETTER_AUTH_SECRET, BETTER_AUTH_URL, DATABASE_URL (auth), NEXT_PUBLIC_API_URL
- [ ] T049 [US4] Update Railway FRONTEND_URL to Vercel production URL for CORS
- [ ] T050 [US4] Redeploy Vercel for environment variables to take effect
- [ ] T051 [US4] Verify frontend loads at https://<vercel-url> without CORS errors
- [ ] T052 [US4] Create deployment.md with step-by-step deployment guide in specs/001-integration-deployment/deployment.md
- [ ] T053 [US4] Update README.md with project overview and setup links in README.md

**Checkpoint**: User Story 4 complete - production deployment fully functional

---

## Phase 7: Smoke Tests & Validation

**Purpose**: End-to-end verification of complete integration

**Independent Test**: Run complete smoke test sequence manually

### Manual Smoke Test Sequence

- [ ] T054 [P] Test signup: POST /api/auth/sign-up → user created, auto-logged-in
- [ ] T055 [P] Test signin: POST /api/auth/sign-in → JWT token returned
- [ ] T056 [P] Test session persistence: refresh page → still logged in
- [ ] T057 [P] Test create task: POST /api/{user_id}/tasks → 201 Created with task data
- [ ] T058 [P] Test fetch tasks: GET /api/{user_id}/tasks → 200 OK with task list
- [ ] T059 [P] Test toggle completion: PATCH /api/{user_id}/tasks/{id}/complete → 200 OK
- [ ] T060 [P] Test delete task: DELETE /api/{user_id}/tasks/{id} → 204 No Content
- [ ] T061 [P] Test unauthorized access: access /tasks without auth → redirect to login
- [ ] T062 [P] Test user isolation: attempt to access another user's task → 403 Forbidden
- [ ] T063 [P] Verify health checks: GET /health (backend) and GET /api/health (frontend) → 200 OK

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Documentation completeness and final validation

- [ ] T064 [P] Verify .env and .env.local are in .gitignore (backend/.gitignore, frontend/.gitignore)
- [ ] T065 [P] Verify BETTER_AUTH_SECRET is NOT committed to Git history
- [ ] T066 [P] Create specs/001-integration-deployment/checklists/deployment-checklist.md
- [ ] T067 [P] Update root README.md with quickstart links and architecture overview
- [ ] T068 [P] Run complete quickstart.md validation (local setup from scratch)
- [ ] T069 [P] Run complete deployment.md validation (production deployment from scratch)
- [ ] T070 [P] Document troubleshooting guide in quickstart.md Troubleshooting section

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - **BLOCKS all user stories**
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P1 → P2 → P2)
- **Smoke Tests (Phase 7)**: Depends on all user stories complete
- **Polish (Phase 8)**: Depends on smoke tests passing

### User Story Dependencies

- **User Story 1 (P1)**: Local dev environment - can start after Foundational
- **User Story 2 (P1)**: Authentication - can start after Foundational (independent of US1)
- **User Story 3 (P2)**: Task management - can start after Foundational + US2 complete (needs auth)
- **User Story 4 (P2)**: Production deployment - can start after US1, US2, US3 validated locally

### Within Each User Story

- Models/config before services
- Services before endpoints/UI
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- **Phase 1 (Setup)**: T002, T003, T004, T005 can all run in parallel [P]
- **Phase 2 (Foundational)**: T010, T011, T012, T013 can run in parallel [P]
- **Phase 3 (US1)**: T014, T015, T016 can run in parallel; T017, T018 can run in parallel
- **Phase 4 (US2)**: T023, T024 can run in parallel; T027, T028 can run in parallel
- **Phase 5 (US3)**: T032, T033 can run in parallel; T035, T036 can run in parallel
- **Phase 6 (US4)**: T044, T045 can run in parallel; T047, T048 can run in parallel
- **Phase 7 (Smoke Tests)**: All test tasks T054-T063 can run in parallel [P]
- **Phase 8 (Polish)**: All tasks T064-T070 can run in parallel [P]

---

## Parallel Example: User Story 1 (Local Development)

```bash
# Launch all CORS tasks together:
Task: "T014 [US1] Add FastAPI CORS middleware in backend/src/main.py"
Task: "T015 [US1] Configure CORS to allow Authorization and Content-Type headers"

# Launch all connection verification tasks together:
Task: "T017 [US1] Verify frontend can connect to backend"
Task: "T018 [US1] Verify Better Auth connects to Neon"
```

---

## Parallel Example: User Story 3 (Task Management)

```bash
# Launch all backend endpoint verifications together:
Task: "T032 [US3] Verify backend task endpoints exist"

# Launch all frontend client tasks together:
Task: "T033 [US3] Configure api-client.ts to use NEXT_PUBLIC_API_URL"
Task: "T034 [US3] Implement Bearer token authorization header"

# Launch all component tasks together:
Task: "T035 [US3] Create task form component"
Task: "T036 [US3] Create task list component"
```

---

## Implementation Strategy

### MVP First (User Stories 1 + 2 + 3 Local Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (**CRITICAL** - blocks all stories)
3. Complete Phase 3: User Story 1 (local dev environment)
4. Complete Phase 4: User Story 2 (authentication)
5. Complete Phase 5: User Story 3 (task management)
6. **STOP and VALIDATE**: Run smoke tests locally (T054-T063)
7. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test locally → Document quickstart
3. Add User Story 2 → Test authentication → Verify session
4. Add User Story 3 → Test task CRUD → Verify user isolation
5. Add User Story 4 → Deploy to production → Run production smoke tests
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (local dev environment + docs)
   - Developer B: User Story 2 (authentication)
   - Developer C: User Story 3 (task management UI + API integration)
3. All developers: User Story 4 together (production deployment)
4. Stories complete and integrate independently

---

## MVP Scope (Minimum Viable Product)

**MVP = T001-T043** (Phases 1-5, local development only)

- ✅ Phase 1: Setup (T001-T005)
- ✅ Phase 2: Foundational (T006-T013)
- ✅ Phase 3: User Story 1 - Local dev environment (T014-T022)
- ✅ Phase 4: User Story 2 - Authentication (T023-T031)
- ✅ Phase 5: User Story 3 - Task management (T032-T043)

**MVP Validation**: Run smoke tests locally (T054-T063)

**Production Deployment** (Phase 6, T044-T053) can be deferred if MVP validation is sufficient for demo/stakeholders.

---

## Task Summary

| Phase | Description | Task Count | Story |
|-------|-------------|------------|-------|
| Phase 1 | Setup | 5 | N/A |
| Phase 2 | Foundational | 8 | N/A |
| Phase 3 | User Story 1 (Local Dev) | 9 | US1 |
| Phase 4 | User Story 2 (Auth) | 9 | US2 |
| Phase 5 | User Story 3 (Tasks) | 12 | US3 |
| Phase 6 | User Story 4 (Deploy) | 10 | US4 |
| Phase 7 | Smoke Tests | 10 | N/A |
| Phase 8 | Polish | 7 | N/A |
| **Total** | | **70** | |

**Parallel Tasks**: 35 tasks marked [P] (50% parallelizable)

**MVP Tasks**: 43 tasks (Phases 1-5)

---

## Notes

- [P] tasks = different files, no dependencies within phase
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- **CRITICAL**: Complete Phase 2 (Foundational) before starting any user story
- **MVP**: Can stop after Phase 5 for local-only demo
- **Production**: Complete all phases for full deployment

---

**Last Updated**: 2026-04-02  
**Feature**: 001-integration-deployment  
**Status**: Ready for implementation
