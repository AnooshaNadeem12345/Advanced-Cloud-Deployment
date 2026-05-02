# Implementation Plan: Integration & Deployment

**Branch**: `001-integration-deployment` | **Date**: 2026-04-02 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-integration-deployment/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Wire together three completed services (Task API, Auth Layer, Frontend App) into a production-deployable system. Provision Neon PostgreSQL with dual schemas, configure environment variables across all services, deploy FastAPI to Railway/Render, deploy Next.js to Vercel, and verify end-to-end functionality via smoke tests.

## Technical Context

**Language/Version**: Python 3.12 (FastAPI), TypeScript/Next.js 16+ (Frontend)
**Primary Dependencies**: FastAPI, SQLModel, Neon Serverless Driver, Better Auth, Next.js App Router
**Storage**: Neon Serverless PostgreSQL (single database, two schemas: auth + tasks)
**Testing**: pytest (backend smoke tests), manual e2e verification
**Target Platform**: Cloud deployment (Railway/Render for backend, Vercel for frontend)
**Project Type**: web (frontend + backend independently deployable)
**Performance Goals**: Health checks return within 2 seconds, setup time under 15 minutes
**Constraints**: No new features, no code changes to Specs 1-3, BETTER_AUTH_SECRET never in version control
**Scale/Scope**: Single developer deployment, production-ready for initial user base

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Compliance | Notes |
|-----------|------------|-------|
| I. Independent Specifications | ✅ PASS | Each service remains independently deployable; integration does not couple deployment |
| II. Separation of Concerns | ✅ PASS | Backend owns business logic, Auth owns identity, Frontend owns UI; integration only wires them |
| III. Service Communication | ✅ PASS | All services communicate via REST APIs only; no cross-service database access |
| IV. Layered Backend Structure | ✅ PASS | No changes to backend layering; only deployment configuration |
| V. User Ownership Enforcement | ✅ PASS | No changes to ownership logic; environment wiring preserves existing enforcement |
| VI. Structured Error Handling | ✅ PASS | No changes to error handling patterns |
| Technology Stack | ✅ PASS | Uses established stack: FastAPI, Next.js, Neon, Better Auth |
| API Design Standards | ✅ PASS | No API changes; only CORS configuration for cross-origin requests |
| Governance | ✅ PASS | Constitution compliance review passed |

**GATE RESULT**: ✅ PASS - Proceed to Phase 0

## Project Structure

### Documentation (this feature)

```text
specs/001-integration-deployment/
├── plan.md              # This file (implementation plan)
├── research.md          # Phase 0 output (infrastructure research)
├── data-model.md        # Phase 1 output (database schema design)
├── quickstart.md        # Phase 1 output (local + production setup)
├── env-mapping.md       # Phase 1 output (environment variable reference)
├── deployment.md        # Phase 1 output (step-by-step deploy guide)
├── contracts/           # Phase 1 output (API contracts for integration)
│   └── integration-api.md
└── tasks.md             # Phase 2 output (task breakdown - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/          # SQLModel entities (tasks, users)
│   ├── services/        # Business logic layer
│   ├── api/             # FastAPI routes
│   └── config.py        # Environment configuration
├── tests/
│   ├── integration/     # Smoke tests for e2e verification
│   └── conftest.py      # Test fixtures
├── .env                 # Local environment variables
├── .env.example         # Environment template
└── requirements.txt     # Python dependencies

frontend/
├── src/
│   ├── app/             # Next.js App Router pages
│   ├── components/      # React components
│   ├── lib/
│   │   ├── api-client.ts  # Centralized API client
│   │   └── auth-client.ts # Authentication client
│   └── middleware.ts    # Auth middleware
├── .env.local           # Local environment variables
├── .env.example         # Environment template
└── package.json         # Node dependencies

history/
└── prompts/
    └── integration-deployment/  # PHR records for this feature
```

**Structure Decision**: Using Option 2 (Web application) with existing `backend/` and `frontend/` directories. No new source directories created—integration only adds configuration files, environment templates, and deployment documentation.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations detected. Constitution compliance: ✅ PASS

---

## Phase 0: Research (COMPLETED ✅)

**Status**: Complete  
**Date**: 2026-04-02  
**Output**: `research.md`

### Research Topics Completed

| # | Topic | Decision | Status |
|---|-------|----------|--------|
| 1 | Neon Schema Separation | Single DB, two schemas (auth + tasks) | ✅ Resolved |
| 2 | FastAPI CORS | Built-in CORSMiddleware with explicit origins | ✅ Resolved |
| 3 | Vercel Env Management | Dashboard UI (not CLI or vercel.json) | ✅ Resolved |
| 4 | Backend Hosting | Railway (Render alternative) | ✅ Resolved |
| 5 | Better Auth Production | JWT mode, shared secret | ✅ Resolved |
| 6 | Environment Strategy | Shared secret, separate configs | ✅ Resolved |
| 7 | Smoke Tests | Manual checklist (automation deferred) | ✅ Resolved |
| 8 | Local Dev Setup | Direct execution (no Docker) | ✅ Resolved |
| 9 | Deploy Order | Backend first, then frontend | ✅ Resolved |
| 10 | README Structure | Comprehensive guide | ✅ Resolved |

**All NEEDS CLARIFICATION markers resolved**: ✅

---

## Phase 1: Design & Contracts (COMPLETED ✅)

**Status**: Complete  
**Date**: 2026-04-02  
**Outputs**: `data-model.md`, `contracts/`, `quickstart.md`, `env-mapping.md`, `deployment.md`

### 1. Data Model Design

**File**: `data-model.md`

**Key Decisions**:
- Single Neon database with two schemas: `auth` (Better Auth) and `tasks` (Task API)
- Connection strings differ only by schema parameter: `?schema=auth` vs `?schema=tasks`
- `tasks.users` table denormalizes user data for query isolation (no cross-schema joins)
- Alembic manages tasks schema migrations
- Better Auth auto-migrates auth schema on first run

**Entities**:
- `auth.users`, `auth.sessions`, `auth.accounts`, `auth.verification_tokens`
- `tasks.users` (read-only reference), `tasks.tasks`

---

### 2. API Contracts

**File**: `contracts/integration-api.md`

**Endpoints Documented**:
- Health check: `GET /health`
- Auth: `POST /api/auth/sign-up`, `POST /api/auth/sign-in`, `POST /api/auth/sign-out`
- Tasks: CRUD operations on `/api/{user_id}/tasks`
- Toggle completion: `PATCH /api/{user_id}/tasks/{task_id}/complete`

**Integration Points**:
- JWT authentication via `Authorization: Bearer <token>` header
- CORS configured for frontend origin (localhost + production)
- Standardized error response format
- User isolation enforced (403 on user ID mismatch)

---

### 3. Environment Variable Mapping

**File**: `env-mapping.md`

**Critical Rule**: `BETTER_AUTH_SECRET` must be **identical** in both services

**Variables Mapped**:
- Next.js: `BETTER_AUTH_SECRET`, `BETTER_AUTH_URL`, `DATABASE_URL`, `NEXT_PUBLIC_API_URL`
- FastAPI: `BETTER_AUTH_SECRET`, `DATABASE_URL`, `FRONTEND_URL`, `PORT`

**Environments Covered**:
- Local development (`.env.local` / `.env`)
- Production (Vercel Dashboard / Railway Dashboard)

---

### 4. Quick Start Guide

**File**: `quickstart.md`

**Sections**:
- Prerequisites (Node.js, Python, Git, Neon account)
- Local development setup (15 minutes)
- Production deployment (30 minutes)
- Verification checklist
- Troubleshooting guide

---

### 5. Deployment Guide

**File**: `deployment.md`

**Step-by-Step Instructions**:
1. Neon database provisioning (schema creation)
2. Shared secret generation
3. FastAPI deployment to Railway
4. Next.js deployment to Vercel
5. Environment configuration
6. Verification and smoke tests
7. Post-deployment (custom domains, monitoring)

**Includes**:
- Deployment architecture diagram
- Configuration screenshots (described)
- Troubleshooting for common issues
- Rollback procedures

---

## Phase 2: Constitution Re-Check (COMPLETED ✅)

**Status**: Complete  
**Date**: 2026-04-02

Re-evaluating constitution compliance after design completion:

| Principle | Compliance | Notes |
|-----------|------------|-------|
| I. Independent Specifications | ✅ PASS | Services remain independently deployable |
| II. Separation of Concerns | ✅ PASS | Integration only wires existing services |
| III. Service Communication | ✅ PASS | REST APIs only, no cross-service DB access |
| IV. Layered Backend Structure | ✅ PASS | No changes to backend layering |
| V. User Ownership Enforcement | ✅ PASS | Environment wiring preserves enforcement |
| VI. Structured Error Handling | ✅ PASS | No changes to error patterns |
| Technology Stack | ✅ PASS | Uses established stack |
| API Design Standards | ✅ PASS | CORS configuration only, no API changes |
| Governance | ✅ PASS | Compliance review passed |

**GATE RESULT**: ✅ PASS - Ready for `/sp.tasks`

---

## Implementation Order

**Priority**: Sequential (must follow order)

1. **Provision Neon Database** (10 min)
   - Create project
   - Create schemas (auth, tasks)
   - Get connection strings

2. **Deploy FastAPI Backend** (15 min)
   - Deploy to Railway
   - Configure environment variables
   - Verify health check

3. **Deploy Next.js Frontend** (15 min)
   - Deploy to Vercel
   - Configure environment variables
   - Update backend CORS

4. **Run Smoke Tests** (10 min)
   - Authentication flow
   - Task CRUD operations
   - Security verification

**Total Estimated Time**: 50 minutes

---

## Deliverables Summary

| File | Purpose | Status |
|------|---------|--------|
| `plan.md` | This implementation plan | ✅ Complete |
| `research.md` | Phase 0 infrastructure decisions | ✅ Complete |
| `data-model.md` | Database schema design | ✅ Complete |
| `contracts/integration-api.md` | API contracts for integration | ✅ Complete |
| `quickstart.md` | Local + production setup guide | ✅ Complete |
| `env-mapping.md` | Environment variable reference | ✅ Complete |
| `deployment.md` | Step-by-step deployment guide | ✅ Complete |
| `tasks.md` | Task breakdown (Phase 2, via `/sp.tasks`) | ⏳ Pending |

---

## Next Steps

**Ready for**: `/sp.tasks` command

**Tasks will cover**:
1. Neon schema provisioning
2. Backend CORS configuration
3. Environment variable setup (local + production)
4. Backend deployment to Railway
5. Frontend deployment to Vercel
6. End-to-end smoke tests
7. README updates

**Success Criteria**:
- All services deployed and accessible
- Health checks pass
- Authentication flow works end-to-end
- Task CRUD operations work
- User isolation enforced
