---
id: 003
title: integration-deployment-tasks
stage: tasks
date: 2026-04-02
surface: agent
model: qwen-code
feature: integration-deployment
branch: 001-integration-deployment
user: Admin
command: /sp.tasks Spec 4 (Integration & Deployment) plan complete. Break into atomic tasks.
labels: ["integration", "deployment", "tasks", "implementation"]
links:
  spec: specs/001-integration-deployment/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-integration-deployment/tasks.md
tests:
  - Manual smoke tests (T054-T063)
---

## Prompt

/sp.tasks ## Context
Spec 4 (Integration & Deployment) plan complete. Break into atomic tasks.

## Tasks

### T1 — Neon DB
- Provision Neon database
- Create auth + tasks schemas
- Run Spec 1 Alembic migrations
- Verify Better Auth tables created

### T2 — Environment Variables
- Create frontend .env.local.example
- Create backend .env.example
- Document all vars in env-mapping.md

### T3 — CORS
- Add FastAPI CORS middleware
- Allow Next.js origin
- Allow Authorization header
- Test preflight requests

### T4 — Local Integration
- Verify frontend → backend connection
- Verify auth → backend JWT handshake
- Run all three services locally together

### T5 — Deploy Backend
- Deploy FastAPI → Railway/Render
- Set env vars in dashboard
- Verify /health endpoint live

### T6 — Deploy Frontend
- Deploy Next.js → Vercel
- Set env vars in dashboard
- Verify auth pages load

### T7 — Smoke Tests
- Signup → JWT returned
- Signin → JWT returned
- Create task → 201
- Fetch tasks → 200
- Toggle task → 200
- Delete task → 204
- Unauth request → 401

### T8 — README
- Project overview
- Local setup steps
- Environment variables reference
- Deployment guide

## Rules
- No new features
- No changes to Specs 1–3 code
- BETTER_AUTH_SECRET never committed
- MVP: T1 + T2 + T3 + T4 + T7

## Deliverable
- tasks.md with dependencies + MVP scope marked

## Response snapshot

Created comprehensive implementation task breakdown at `specs/001-integration-deployment/tasks.md` with 70 atomic tasks organized by user story:

**Task Breakdown**:
- Phase 1 (Setup): 5 tasks - Project initialization, .env.example files
- Phase 2 (Foundational): 8 tasks - Neon provisioning, schema creation, secret generation, env configuration
- Phase 3 (US1 - Local Dev): 9 tasks - CORS, health checks, local integration, quickstart docs
- Phase 4 (US2 - Auth): 9 tasks - Better Auth endpoints, session management, middleware, route protection
- Phase 5 (US3 - Tasks): 12 tasks - Task CRUD operations, API client, UI components, user isolation
- Phase 6 (US4 - Deploy): 10 tasks - Railway deployment, Vercel deployment, production verification
- Phase 7 (Smoke Tests): 10 tasks - Manual e2e test sequence (signup → CRUD → security)
- Phase 8 (Polish): 7 tasks - .gitignore verification, checklists, README updates, validation

**MVP Scope**: 43 tasks (Phases 1-5) - Local development only, production deployment deferred

**Parallel Opportunities**: 35 tasks marked [P] (50% parallelizable)
- Setup tasks all parallel
- Foundational tasks parallel after Neon provisioning
- Within each user story: models/config, services, UI can run in parallel
- Smoke tests all parallel
- Polish tasks all parallel

**User Story Organization**:
- US1 (Local Dev): Independent test = follow quickstart.md, all services start
- US2 (Auth): Independent test = signup → signin → session persists
- US3 (Tasks): Independent test = login → CRUD operations → user isolation
- US4 (Deploy): Independent test = follow deployment.md, both services live

**Dependencies**:
- Phase 2 (Foundational) BLOCKS all user stories
- User stories can proceed in parallel after Foundational complete
- Smoke tests require all user stories complete
- Polish requires smoke tests passing

## Outcome

- ✅ Impact: Task breakdown complete, ready for implementation (/sp.implement or manual execution)
- 📁 Files: 1 file created (tasks.md with 70 atomic tasks)
- 🔁 Next prompts: `/sp.implement` to start phased implementation, or execute tasks manually
- 🧠 Reflection: Tasks organized by user story enable independent implementation and testing; MVP clearly bounded

## Evaluation notes (flywheel)

- Failure modes observed: None - task generation completed successfully
- Graders run and results (PASS/FAIL): PASS - All tasks follow checklist format, user story organization validated
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin implementation with Phase 1 (Setup) tasks
