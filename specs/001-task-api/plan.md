# Implementation Plan: Task Management REST API

**Branch**: `001-task-api` | **Date**: 2026-03-01 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-task-api/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a production-grade, user-isolated REST API for task management with strict ownership enforcement and JWT-based authentication. The API enables authenticated users to create, read, update, delete, and toggle completion of personal tasks. All operations enforce user isolation at the service layer with database queries filtered by authenticated user ID.

## Technical Context

**Language/Version**: Python 3.12
**Primary Dependencies**: FastAPI, SQLModel, PyJWT, python-dotenv
**Storage**: Neon Serverless PostgreSQL
**Testing**: pytest, pytest-asyncio, httpx (for API tests)
**Target Platform**: Linux server (containerized deployment)
**Project Type**: Backend API (single project)
**Performance Goals**: p95 latency < 200ms, 1000 req/s throughput
**Constraints**: JWT max expiration 7 days, stateless verification only
**Scale/Scope**: Single backend service with 6 endpoints, 1 primary entity (Task)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Compliance Check | Status |
|-----------|-----------------|--------|
| I. Independent Specifications | Backend Core API is independently runnable and testable | ✅ PASS |
| II. Separation of Concerns | Backend owns business logic and persistence; Auth layer owns identity | ✅ PASS |
| III. Service Communication | REST API only; no cross-service DB access | ✅ PASS |
| IV. Layered Backend Structure | Routes → Services → Repositories → Database enforced | ✅ PASS |
| V. User Ownership Enforcement | All queries filtered by user_id at service layer | ✅ PASS |
| VI. Structured Error Handling | Standardized error responses; no unhandled exceptions | ✅ PASS |
| Technology Stack | Python 3.12, FastAPI, SQLModel, Neon PostgreSQL, Alembic | ✅ PASS |
| Authentication | Better Auth JWT mode; stateless verification; max 7-day expiry | ✅ PASS |
| API Design Standards | RESTful, JWT required, 401/403 error codes | ✅ PASS |

**Gate Result**: ALL PASS - Proceed to Phase 0

### Post-Design Constitution Check (Phase 1 Complete)

| Artifact | Constitution Alignment | Verified |
|----------|----------------------|----------|
| research.md | All technology decisions align with backend stack | ✅ |
| data-model.md | Task entity with user_id FK, indexes for performance | ✅ |
| contracts/openapi.yaml | RESTful, JWT required, 401/403 errors | ✅ |
| quickstart.md | Independent setup, runnable backend only | ✅ |
| Project structure | Routes → Services → Repositories → Database | ✅ |

**Final Gate Result**: ALL PASS - Ready for task breakdown

## Project Structure

### Documentation (this feature)

```text
specs/001-task-api/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
│   └── openapi.yaml     # OpenAPI 3.0 specification
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py        # FastAPI routes (endpoints)
│   │   └── deps.py          # Dependencies (JWT verification, user extraction)
│   ├── models/
│   │   ├── __init__.py
│   │   └── task.py          # SQLModel Task entity
│   ├── services/
│   │   ├── __init__.py
│   │   └── task_service.py  # Business logic, ownership enforcement
│   ├── repositories/
│   │   ├── __init__.py
│   │   └── task_repository.py # DB access, user_id filtering
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── tasks.py         # Pydantic schemas (create, update, response)
│   │   └── common.py        # Common response format
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py        # Environment configuration
│   │   └── security.py      # JWT verification utilities
│   └── main.py              # FastAPI app initialization
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Pytest fixtures
│   ├── unit/
│   │   ├── test_repositories.py
│   │   └── test_services.py
│   ├── integration/
│   │   └── test_routes.py
│   └── contract/
│       └── test_api_contract.py
├── alembic/
│   ├── versions/
│   │   └── initial_migration.py
│   └── env.py
├── alembic.ini
├── requirements.txt
├── .env.example
└── pytest.ini
```

**Structure Decision**: Backend API structure following constitution Principle IV (Layered Backend Structure). Clear separation: Routes (api/) → Services → Repositories → Database. Tests mirror source structure with unit, integration, and contract layers.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
