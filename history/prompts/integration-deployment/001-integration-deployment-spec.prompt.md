---
id: 001
title: integration-deployment-spec
stage: spec
date: 2026-04-02
surface: agent
model: qwen-code
feature: integration-deployment
branch: 001-integration-deployment
user: Admin
command: /sp.specify All three specs complete and green. This is the final spec — Integration & Deployment. Wire all three services together, provision infrastructure, configure environments, and verify end-to-end.
labels: ["integration", "deployment", "infrastructure", "spec"]
links:
  spec: specs/001-integration-deployment/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-integration-deployment/spec.md
  - specs/001-integration-deployment/checklists/requirements.md
tests:
  - specs/001-integration-deployment/checklists/requirements.md (validation checklist)
---

## Prompt

All three specs complete and green. This is the final spec — Integration & Deployment. Wire all three services together, provision infrastructure, configure environments, and verify end-to-end.

## Architecture Principles
- No new features — integration only
- Each service remains independently deployable
- Single source of truth for environment variables
- All services communicate via REST only
- Shared secret BETTER_AUTH_SECRET set identically in both services

## Scope
### In Scope
1. Neon PostgreSQL provisioning (two schemas: auth + tasks)
2. Environment variables — complete mapping across all services
3. CORS configuration on FastAPI for Next.js origin
4. End-to-end smoke tests (signup → create task → fetch tasks)
5. Local development docker-compose (optional)
6. Production deployment
   - FastAPI → Railway / Render
   - Next.js → Vercel
7. Health check verification
8. README — full project setup guide

### Out of Scope
- New features
- CI/CD pipelines
- Monitoring / alerting
- Performance optimization

## Integration Points
Frontend → Backend:
- NEXT_PUBLIC_API_URL → FastAPI base URL
- Authorization: Bearer <token> on every request

Frontend → Auth:
- BETTER_AUTH_URL → Next.js base URL
- DATABASE_URL → Neon (auth tables)

Backend → DB:
- DATABASE_URL → Neon (tasks table)

Shared:
- BETTER_AUTH_SECRET → identical in both services

## Environment Variables
### Next.js (.env.local)
- BETTER_AUTH_SECRET=
- BETTER_AUTH_URL=
- DATABASE_URL=
- NEXT_PUBLIC_API_URL=

### FastAPI (.env)
- BETTER_AUTH_SECRET=
- DATABASE_URL=

## Deliverables
- spec.md: integration requirements, env mapping, deployment targets
- requirements.md: checklist, all items pass, no [NEEDS CLARIFICATION]

## Response snapshot

Created integration and deployment specification at `specs/001-integration-deployment/spec.md` with:

- **4 User Stories**: Local dev setup (P1), User authentication (P1), Task management (P2), Production deployment (P2)
- **12 Functional Requirements**: Database provisioning, environment configuration, CORS, authorization, health checks, e2e tests, deployment documentation
- **7 Success Criteria**: All measurable and technology-agnostic (setup time <15min, health checks <2s, 100% env documentation, etc.)
- **Quality Checklist**: Created at `specs/001-integration-deployment/checklists/requirements.md` - all 16 items passed validation
- **Zero [NEEDS CLARIFICATION] markers**: All requirements are testable and unambiguous

## Outcome

- ✅ Impact: Specification complete and ready for planning phase (`/sp.plan`)
- 🧪 Tests: Quality checklist created with 16/16 items passing validation
- 📁 Files: 2 files created (spec.md, checklists/requirements.md)
- 🔁 Next prompts: `/sp.plan` to create technical architecture plan
- 🧠 Reflection: Integration spec focuses on wiring existing services together without introducing new features

## Evaluation notes (flywheel)

- Failure modes observed: None - spec generation completed successfully
- Graders run and results (PASS/FAIL): PASS - All checklist items validated
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Proceed to `/sp.plan` for technical architecture
