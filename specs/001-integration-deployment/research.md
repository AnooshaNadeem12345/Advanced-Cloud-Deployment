# Research: Integration & Deployment Infrastructure

**Feature**: 001-integration-deployment  
**Date**: 2026-04-02  
**Purpose**: Resolve all technical unknowns and document infrastructure decisions for wiring services together

---

## Decision 1: Neon PostgreSQL Schema Separation Strategy

**Decision**: Use single Neon database with two logically separated schemas: `auth` and `tasks`

**Rationale**:
- Simpler connection string management (one DATABASE_URL)
- Both schemas share the same connection pool
- Easier backups and migrations
- Neon's serverless architecture handles scaling automatically
- Schema separation provides logical boundary without operational complexity of multiple databases

**Alternatives Considered**:
- **Two separate Neon databases**: More isolation but doubles connection strings, complicates connection pooling, and increases cost
- **Single schema with table prefixes**: Less clear separation, harder to manage migrations independently
- **Separate database providers**: Unnecessary complexity for a single application

**Implementation Notes**:
- Auth tables: `auth.users`, `auth.sessions`, `auth.accounts`
- Task tables: `tasks.tasks`, `tasks.users` (read-only reference)
- Both services connect to same DATABASE_URL but query different schemas
- Migrations run separately: Alembic for tasks schema, Better Auth migration for auth schema

---

## Decision 2: FastAPI CORS Middleware Configuration

**Decision**: Use FastAPI's built-in `CORSMiddleware` with explicit origin allowlist

**Rationale**:
- FastAPI's CORSMiddleware is production-tested and well-documented
- Explicit origin list (no wildcards in production) provides security
- Supports credentials (cookies, authorization headers)
- Minimal configuration overhead

**Configuration Pattern**:
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Local dev
        "https://your-app.vercel.app",  # Production
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Alternatives Considered**:
- **Custom CORS middleware**: Unnecessary complexity; built-in solution is sufficient
- **Proxy through same domain**: Adds infrastructure complexity; violates independent deployment principle
- **Disable CORS for development**: Security risk; inconsistent behavior between environments

**Security Notes**:
- Never use `allow_origins=["*"]` with `allow_credentials=True`
- Environment variable `FRONTEND_URL` controls production origin
- Local development uses hardcoded localhost:3000

---

## Decision 3: Vercel Environment Variable Setup

**Decision**: Configure all environment variables through Vercel Dashboard UI (not CLI or vercel.json)

**Rationale**:
- Vercel Dashboard provides visual management and environment separation (Preview/Development/Production)
- Secrets are encrypted and never exposed in build logs
- No risk of committing `.env` files accidentally
- Supports runtime environment variables (NEXT_PUBLIC_*) and build-time variables

**Required Variables**:
- `BETTER_AUTH_SECRET` (sensitive, production-only)
- `BETTER_AUTH_URL` (points to production Next.js URL)
- `DATABASE_URL` (Neon connection string with auth schema)
- `NEXT_PUBLIC_API_URL` (points to deployed FastAPI backend)

**Alternatives Considered**:
- **vercel.json**: Would commit sensitive data to version control (security risk)
- **Vercel CLI**: Less visual; harder to audit; requires CLI access
- **Vercel API**: Overly complex for single-deployment scenario

**Best Practices**:
- Use Vercel's "Environment Variables" UI in project settings
- Set variables for all three environments (Preview, Development, Production)
- Mark sensitive variables as "Sensitive" (hidden from preview deployments)
- Document all variables in `.env.example` (without values)

---

## Decision 4: Railway/Render FastAPI Deployment

**Decision**: Deploy FastAPI to Railway (preferred) or Render (alternative)

**Railway Configuration**:
- Connect GitHub repository
- Set root directory to `backend/`
- Use `Dockerfile` or buildpack detection (Python)
- Configure environment variables in Railway Dashboard
- Use Neon DATABASE_URL directly (no connection pooling needed—Neon is serverless)

**Render Configuration** (alternative):
- Create "Web Service"
- Root directory: `backend`
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn src.main:app --host 0.0.0.0 --port $PORT`
- Environment variables in Render Dashboard

**Rationale for Railway**:
- Simpler UI and faster deployment
- Better Python/FastAPI support out-of-the-box
- Free tier available for development
- Automatic HTTPS and custom domain support

**Alternatives Considered**:
- **Heroku**: Free tier removed; more expensive for hobby projects
- **AWS/GCP**: Overly complex; requires DevOps expertise
- **Vercel for Backend**: Not optimized for long-running Python processes
- **Self-hosted VPS**: Requires maintenance, monitoring, and manual scaling

**Deployment Checklist**:
- [ ] `requirements.txt` includes all dependencies
- [ ] `PORT` environment variable used in uvicorn config
- [ ] Health check endpoint at `/health`
- [ ] CORS configured for production frontend URL
- [ ] All environment variables set in Railway Dashboard
- [ ] Logs accessible for debugging

---

## Decision 5: Better Auth Production Checklist

**Decision**: Use Better Auth with JWT mode and shared secret across services

**Production Requirements**:
1. **BETTER_AUTH_SECRET**: Generate cryptographically secure random string (min 32 characters)
   - Use `openssl rand -hex 32` or `crypto.randomBytes(32).toString('hex')`
   - Set identically in both Next.js and FastAPI environment variables
   - Never commit to version control

2. **BETTER_AUTH_URL**: Point to production Next.js URL
   - Example: `https://your-app.vercel.app`
   - Used by Better Auth for callback URLs and redirects

3. **JWT Configuration**:
   - Token expiration: 7 days (maximum recommended)
   - Stateless verification in backend (no session lookup)
   - Backend validates JWT signature using shared secret

4. **Database Schema**:
   - Better Auth creates tables in `auth` schema
   - Tables: `auth.users`, `auth.sessions`, `auth.accounts`, `auth.verification_tokens`
   - Run Better Auth migration during deployment

5. **Security Hardening**:
   - HTTPS enforced in production (Vercel provides automatically)
   - Rate limiting on auth endpoints (implement in Next.js API routes)
   - Password complexity requirements enforced on signup
   - Account lockout after failed attempts (optional, future enhancement)

**Alternatives Considered**:
- **Auth0**: Overly complex for this use case; adds external dependency
- **NextAuth.js**: Tied to Next.js; harder to integrate with FastAPI backend
- **Custom JWT implementation**: Reinventing the wheel; security risks

**Integration Pattern**:
```
Frontend (Next.js)
  ↓ BETTER_AUTH_URL
Better Auth (running in Next.js)
  ↓ JWT token (signed with BETTER_AUTH_SECRET)
Frontend → Backend (FastAPI)
  ↓ Bearer <token>
Backend verifies JWT using shared BETTER_AUTH_SECRET
```

---

## Decision 6: Environment Variable Strategy

**Decision**: Single source of truth for shared secrets; separate configs per service

**Shared Variables** (must be identical):
- `BETTER_AUTH_SECRET`: Same value in both `.env.local` (Next.js) and `.env` (FastAPI)

**Service-Specific Variables**:

**Next.js (.env.local)**:
```
BETTER_AUTH_SECRET=<shared-secret>
BETTER_AUTH_URL=http://localhost:3000
DATABASE_URL=neon://<user>:<pass>@<host>/<db>?schema=auth
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**FastAPI (.env)**:
```
BETTER_AUTH_SECRET=<shared-secret>
DATABASE_URL=neon://<user>:<pass>@<host>/<db>?schema=tasks
```

**Production Mapping**:

| Variable | Next.js (Vercel) | FastAPI (Railway) |
|----------|------------------|-------------------|
| BETTER_AUTH_SECRET | ✅ Same value | ✅ Same value |
| BETTER_AUTH_URL | ✅ Vercel URL | ❌ Not needed |
| DATABASE_URL | ✅ Neon (auth schema) | ✅ Neon (tasks schema) |
| NEXT_PUBLIC_API_URL | ✅ Railway URL | ❌ Not needed |

**Rationale**:
- Shared secret enables JWT verification across services
- Separate DATABASE_URLs with schema parameter provide logical isolation
- FRONTEND_URL and API_URL point to deployed service URLs
- No circular dependencies

**Security Notes**:
- Add `.env` and `.env.local` to `.gitignore`
- Provide `.env.example` files with placeholder values
- Use Vercel and Railway secret management for production
- Rotate BETTER_AUTH_SECRET if compromised (requires redeployment)

---

## Decision 7: End-to-End Smoke Test Strategy

**Decision**: Manual smoke test checklist (automated tests deferred to future enhancement)

**Smoke Test Sequence**:
1. **Health Checks**:
   - `GET http://localhost:3000/api/health` → 200 OK
   - `GET http://localhost:8000/health` → 200 OK

2. **Authentication Flow**:
   - `POST /api/auth/sign-up` with email/password → User created, auto-logged-in
   - `POST /api/auth/sign-in` with credentials → JWT token returned
   - Refresh page → Session persists

3. **Task Management Flow**:
   - `POST /api/{userId}/tasks` with title → Task created (201 Created)
   - `GET /api/{userId}/tasks` → Tasks list returned with new task
   - `PATCH /api/{userId}/tasks/{id}/complete` → Task toggled
   - `DELETE /api/{userId}/tasks/{id}` → Task removed (204 No Content)

4. **Security Verification**:
   - Access `/tasks` without auth → Redirect to login
   - Attempt to access another user's task → 403 Forbidden
   - Invalid JWT token → 401 Unauthorized

**Automation Deferral**:
- Automated e2e tests (Playwright/Cypress) deferred to future enhancement
- Manual testing sufficient for initial deployment validation
- pytest-based API smoke tests can be added to `backend/tests/integration/`

**Success Criteria**:
- All endpoints return expected status codes
- Session persists across page refreshes
- User isolation enforced (no cross-user data access)
- Health checks pass in both local and production

---

## Decision 8: Local Development Setup

**Decision**: Use direct process execution (no Docker Compose for initial setup)

**Local Development Flow**:
1. Clone repository
2. Install dependencies:
   - Backend: `cd backend && pip install -r requirements.txt`
   - Frontend: `cd frontend && npm install`
3. Copy `.env.example` files to `.env` / `.env.local`
4. Fill in environment variables (Neon URL, Better Auth secret)
5. Run migrations:
   - Backend: `cd backend && alembic upgrade head`
   - Frontend: Better Auth auto-migrates on first run
6. Start services:
   - Backend: `cd backend && uvicorn src.main:app --reload`
   - Frontend: `cd frontend && npm run dev`
7. Verify health checks and run smoke tests

**Docker Compose (Optional Future Enhancement)**:
- Could simplify setup but adds complexity
- Not necessary for initial deployment
- Can be added later for team onboarding

**Rationale**:
- Direct execution provides better debugging experience
- No Docker learning curve for solo developers
- Faster iteration during development
- Production deployment uses platform-native tooling (Vercel/Railway)

---

## Decision 9: Production Deployment Order

**Decision**: Deploy backend first, then frontend

**Deployment Sequence**:
1. **Provision Neon Database**:
   - Create Neon project
   - Copy DATABASE_URL (includes schema parameter)
   - Run backend migrations

2. **Deploy FastAPI Backend**:
   - Deploy to Railway
   - Set environment variables (DATABASE_URL, BETTER_AUTH_SECRET)
   - Verify health check endpoint
   - Note deployed URL (e.g., `https://api.your-app.railway.app`)

3. **Deploy Next.js Frontend**:
   - Deploy to Vercel
   - Set environment variables:
     - `NEXT_PUBLIC_API_URL` = Railway backend URL
     - `BETTER_AUTH_SECRET` = same as backend
     - `BETTER_AUTH_URL` = Vercel frontend URL
     - `DATABASE_URL` = Neon URL (auth schema)
   - Verify deployment

4. **Run Smoke Tests**:
   - Test authentication flow
   - Test task CRUD operations
   - Verify user isolation
   - Check health endpoints

**Rationale**:
- Backend must exist before frontend can connect to it
- NEXT_PUBLIC_API_URL requires deployed backend URL
- Sequential deployment reduces debugging complexity
- Each step can be verified independently

**Rollback Strategy**:
- Vercel: Instant rollback to previous deployment
- Railway: Redeploy previous commit or rollback via UI
- Database: Neon supports branching for safe schema changes

---

## Decision 10: README Documentation Structure

**Decision**: Comprehensive README with separate sections for local and production setup

**README Structure**:
```markdown
# Task Management Application

## Quick Start
- Prerequisites
- 5-minute setup (local development)

## Local Development
- Environment setup
- Database configuration
- Running backend
- Running frontend
- Smoke tests

## Production Deployment
- Neon database provisioning
- Deploy backend to Railway
- Deploy frontend to Vercel
- Environment variable mapping
- Verification checklist

## Architecture
- Service diagram
- Technology stack
- Security model

## Troubleshooting
- Common errors
- Debugging tips
- Support contacts
```

**Rationale**:
- Separates local dev from production concerns
- Provides copy-paste commands for common operations
- Includes troubleshooting section for self-service support
- Architecture section aids onboarding

**Documentation Principles**:
- Assume zero prior knowledge
- Provide exact commands (not descriptions)
- Include expected output for verification
- Link to external docs (Neon, Railway, Vercel) for advanced topics

---

## Summary of All Decisions

| # | Decision | Choice | Impact |
|---|----------|--------|--------|
| 1 | Database Schema | Single Neon DB, two schemas | Simplifies connection management |
| 2 | CORS | FastAPI CORSMiddleware | Secure cross-origin requests |
| 3 | Vercel Env Vars | Dashboard UI | Secure, visual management |
| 4 | Backend Hosting | Railway (Render alternative) | Simple FastAPI deployment |
| 5 | Better Auth | JWT mode, shared secret | Stateless auth across services |
| 6 | Env Strategy | Shared secret, separate configs | Secure, maintainable |
| 7 | Smoke Tests | Manual checklist | Fast validation, automation deferred |
| 8 | Local Dev | Direct execution | Better debugging, no Docker |
| 9 | Deploy Order | Backend first, then frontend | Reduces complexity |
| 10 | README | Comprehensive guide | Self-service onboarding |

**All NEEDS CLARIFICATION markers from spec resolved**: ✅  
**Ready for Phase 1 Design**: ✅
