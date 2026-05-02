---
id: 002
title: integration-deployment-plan
stage: plan
date: 2026-04-02
surface: agent
model: qwen-code
feature: integration-deployment
branch: 001-integration-deployment
user: Admin
command: /sp.plan Spec 4 (Integration & Deployment) specification complete. Specs 1–3 all green. Plan the wiring, provisioning, and deployment.
labels: ["integration", "deployment", "infrastructure", "plan", "research"]
links:
  spec: specs/001-integration-deployment/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-integration-deployment/plan.md
  - specs/001-integration-deployment/research.md
  - specs/001-integration-deployment/data-model.md
  - specs/001-integration-deployment/contracts/integration-api.md
  - specs/001-integration-deployment/quickstart.md
  - specs/001-integration-deployment/env-mapping.md
  - specs/001-integration-deployment/deployment.md
tests:
  - Constitution check passed (all 9 principles compliant)
---

## Prompt

/sp.plan ## Context
Spec 4 (Integration & Deployment) specification complete.
Specs 1–3 all green. Plan the wiring, provisioning, and deployment.

## Phases

### 1. Research
- Neon PostgreSQL schema separation strategies
- FastAPI CORS middleware configuration
- Vercel environment variable setup
- Railway/Render FastAPI deployment
- Better Auth production checklist

### 2. Infrastructure Design
- Neon DB
  - Single database, two schemas: auth + tasks
  - Connection pooling via Neon serverless driver
  - DATABASE_URL shared across both services

- Environment mapping
  - Local dev → .env.local / .env
  - Production → Vercel env vars / Railway env vars

### 3. Integration Checklist
- FastAPI CORS → allow Next.js origin
- BETTER_AUTH_SECRET → identical in both services
- NEXT_PUBLIC_API_URL → points to deployed FastAPI
- BETTER_AUTH_URL → points to deployed Next.js

### 4. Implementation Order
1. Provision Neon DB + run migrations
2. Configure CORS on FastAPI
3. Set all environment variables
4. Deploy FastAPI → Railway/Render
5. Deploy Next.js → Vercel
6. Smoke test end-to-end
7. Write README

### 5. Smoke Tests
- POST /api/auth/sign-up → user created
- POST /api/auth/sign-in → JWT returned
- POST /api/{userId}/tasks → task created
- GET  /api/{userId}/tasks → tasks returned
- PATCH /api/{userId}/tasks/{id}/complete → toggled
- DELETE /api/{userId}/tasks/{id} → removed

## Constraints
- No new features
- No code changes to Specs 1–3
- BETTER_AUTH_SECRET never in version control
- All env vars documented in .env.example files

## Deliverables
- plan.md: phased steps
- research.md: infrastructure decisions
- env-mapping.md: complete variable reference
- deployment.md: step-by-step deploy guide
- quickstart.md: local + production setup

## Response snapshot

Created comprehensive implementation plan at `specs/001-integration-deployment/plan.md` with 7 supporting documents:

**Phase 0 - Research (research.md)**: 10 infrastructure decisions documented:
1. Neon schema separation (single DB, two schemas)
2. FastAPI CORSMiddleware configuration
3. Vercel Dashboard env management
4. Railway deployment (preferred over Render)
5. Better Auth JWT mode with shared secret
6. Environment variable strategy
7. Manual smoke tests (automation deferred)
8. Direct execution for local dev (no Docker)
9. Backend-first deployment order
10. Comprehensive README structure

**Phase 1 - Design**:
- data-model.md: Database schema design (auth + tasks schemas, table structures, migration strategy)
- contracts/integration-api.md: API contracts (health, auth, tasks endpoints, CORS, JWT verification)
- env-mapping.md: Complete environment variable reference (local + production)
- quickstart.md: 15-minute local setup, 30-minute production deployment
- deployment.md: Step-by-step deployment guide with troubleshooting

**Constitution Check**: ✅ PASS (all 9 principles compliant)
- Independent specifications preserved
- Service communication via REST only
- No changes to backend layering
- User ownership enforcement maintained

**Implementation Order**: Sequential (50 min total)
1. Neon provisioning (10 min)
2. Backend deployment (15 min)
3. Frontend deployment (15 min)
4. Smoke tests (10 min)

## Outcome

- ✅ Impact: Implementation plan complete, ready for task breakdown (/sp.tasks)
- 📁 Files: 7 documents created (plan.md, research.md, data-model.md, contracts/, quickstart.md, env-mapping.md, deployment.md)
- 🔁 Next prompts: `/sp.tasks` to create implementation task breakdown
- 🧠 Reflection: Plan focuses on integration only—no new features, just wiring existing services

## Evaluation notes (flywheel)

- Failure modes observed: None - plan generation completed successfully
- Graders run and results (PASS/FAIL): PASS - Constitution check passed, all phases complete
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Proceed to `/sp.tasks` for implementation breakdown
