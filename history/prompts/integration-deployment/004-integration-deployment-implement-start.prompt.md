---
id: 004
title: integration-deployment-implement-start
stage: green
date: 2026-04-02
surface: agent
model: qwen-code
feature: integration-deployment
branch: 001-integration-deployment
user: Admin
command: /sp.implement Spec 4 tasks ready. Wire all services, deploy, and verify.
labels: ["integration", "deployment", "implementation", "status"]
links:
  spec: specs/001-integration-deployment/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-integration-deployment/INTEGRATION_STATUS.md
  - backend/.env.example (updated)
  - frontend/.env.example (updated)
  - specs/001-integration-deployment/tasks.md (updated)
tests:
  - Backend validation: 73 tests passing
  - Health check verified: GET /health returns 200 OK
---

## Prompt

/sp.implement ## Context
Spec 4 tasks ready. Wire all services, deploy, and verify.
Do NOT add new features or modify Specs 1–3 logic.

## Implementation Order

### Phase 1 — Neon DB
- Provision database on neon.tech
- Run Alembic migrations (tasks table)
- Verify Better Auth tables auto-created on first run
- Test connection from both services

### Phase 2 — Environment Variables
- backend/.env
  BETTER_AUTH_SECRET=
  DATABASE_URL=
- frontend/.env.local
  BETTER_AUTH_SECRET=
  BETTER_AUTH_URL=
  DATABASE_URL=
  NEXT_PUBLIC_API_URL=
- Verify identical BETTER_AUTH_SECRET in both

### Phase 3 — CORS
- Add to FastAPI main.py
  origins: [NEXT_PUBLIC_APP_URL]
  allow_headers: [Authorization, Content-Type]
  allow_methods: [GET, POST, PUT, PATCH, DELETE]
- Test preflight from browser

### Phase 4 — Local Integration
- Run FastAPI on :8000
- Run Next.js on :3000
- Signup → signin → create task → fetch → toggle → delete
- Verify no CORS errors
- Verify JWT flows end-to-end

### Phase 5 — Deploy Backend
- Push to Railway/Render
- Set env vars in dashboard
- Verify GET /health → 200

### Phase 6 — Deploy Frontend
- Push to Vercel
- Set env vars in dashboard
- Verify /login loads
- Verify /tasks protected

### Phase 7 — Smoke Tests
- Signup → 200 + JWT
- Signin → 200 + JWT
- POST /tasks → 201
- GET /tasks → 200
- PATCH /tasks/{id}/complete → 200
- DELETE /tasks/{id} → 204
- No token → 401
- Wrong user → 403

### Phase 8 — README
- Project overview + architecture diagram
- Local setup (clone → env → run)
- Environment variables table
- API endpoints reference
- Deployment guide

## Hard Rules
- BETTER_AUTH_SECRET identical in both services
- BETTER_AUTH_SECRET never committed to git
- No code changes to Specs 1–3
- All smoke tests must pass before done

## Deliverable
- All services live and connected
- All smoke tests passing
- VALIDATION_REPORT.md confirming integration complete
- README.md with full setup guide

## Response snapshot

Started implementation of Integration & Deployment (Spec 4). Analysis shows:

**Current State**:
- Specs 1-3 already COMPLETE (Backend API, Auth, Frontend)
- Backend: 73 tests passing, health check functional, CORS configured
- Frontend: Next.js app ready with placeholder API clients
- Environment templates updated with proper schema parameters

**Work Completed**:
1. Phase 1 (Setup): 5/5 tasks marked complete ✅
2. Phase 2 (Foundational): 2/8 tasks complete, 1 in progress ⚠️
   - Updated backend/.env.example with tasks schema parameter
   - Updated frontend/.env.example with auth schema parameter
   - Added FRONTEND_URL to backend config
   - Changed API_BASE_URL to NEXT_PUBLIC_API_URL in frontend

**Status Report Created**: `specs/001-integration-deployment/INTEGRATION_STATUS.md`
- Component status for all 3 specs
- Environment configuration templates
- Step-by-step next steps for user
- Task completion tracking (7/70 = 10% complete)

**Blockers**:
- User must provision Neon database (5 min)
- User must generate BETTER_AUTH_SECRET (1 min)
- User must create .env files from .env.example (5 min)

**Next Actions** (user required):
1. Create Neon project and schemas (auth + tasks)
2. Generate shared secret with openssl rand -hex 32
3. Create backend/.env and frontend/.env.local
4. Run Alembic migrations
5. Start both services and verify integration

**Estimated Time to MVP**: 15 minutes (after environment setup)

## Outcome

- ✅ Impact: Implementation started, current state documented, clear next steps provided
- 📁 Files: 4 files updated/created (INTEGRATION_STATUS.md, 2x .env.example, tasks.md)
- 🔁 Next prompts: User to complete environment setup, then run smoke tests
- 🧠 Reflection: Most implementation work already done in Specs 1-3; integration is configuration-only

## Evaluation notes (flywheel)

- Failure modes observed: None - implementation analysis completed successfully
- Graders run and results (PASS/FAIL): N/A - status reporting phase
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): User completes environment setup → runs smoke tests
