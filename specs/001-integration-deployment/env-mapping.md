# Environment Variable Mapping

**Feature**: 001-integration-deployment  
**Date**: 2026-04-02  
**Purpose**: Complete reference for all environment variables across services and environments

---

## Overview

This document provides the single source of truth for environment variables across:
- **Local Development** (`.env.local` / `.env`)
- **Production** (Vercel / Railway dashboards)

**Critical Rule**: `BETTER_AUTH_SECRET` must be **identical** in both Next.js and FastAPI services.

---

## Shared Secrets

### BETTER_AUTH_SECRET

**Purpose**: JWT signing and verification secret used by Better Auth (Next.js) and FastAPI backend

**Requirements**:
- Minimum 32 characters (256 bits)
- Cryptographically secure random string
- **MUST be identical** in both services
- **NEVER** commit to version control

**Generation**:
```bash
# OpenSSL
openssl rand -hex 32

# Node.js
node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"

# Python
python -c "import secrets; print(secrets.token_hex(32))"
```

**Example Value**: `a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6`

---

## Next.js Environment Variables

### Local Development (`.env.local`)

```bash
# Authentication
BETTER_AUTH_SECRET=<shared-secret-from-above>
BETTER_AUTH_URL=http://localhost:3000

# Database (Auth Schema)
DATABASE_URL=postgresql://user:password@ep-xxx.us-east-2.aws.neon.tech/taskdb?schema=auth

# Backend API
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Production (Vercel Dashboard)

| Variable | Value | Environment | Sensitive |
|----------|-------|-------------|-----------|
| `BETTER_AUTH_SECRET` | `<shared-secret>` | Preview, Development, Production | ✅ Yes |
| `BETTER_AUTH_URL` | `https://your-app.vercel.app` | Preview, Development, Production | ❌ No |
| `DATABASE_URL` | `postgresql://...?schema=auth` | Preview, Development, Production | ✅ Yes |
| `NEXT_PUBLIC_API_URL` | `https://your-api.railway.app` | Preview, Development, Production | ❌ No |

**Vercel Setup Steps**:
1. Go to Vercel Dashboard → Your Project → Settings → Environment Variables
2. Click "Add New"
3. Enter variable name and value
4. Select environments (Preview, Development, Production)
5. Mark as "Sensitive" if contains secrets
6. Click "Save"
7. **Redeploy** for changes to take effect

---

## FastAPI Environment Variables

### Local Development (`.env`)

```bash
# Authentication
BETTER_AUTH_SECRET=<shared-secret-from-above>

# Database (Tasks Schema)
DATABASE_URL=postgresql://user:password@ep-xxx.us-east-2.aws.neon.tech/taskdb?schema=tasks

# CORS
FRONTEND_URL=http://localhost:3000
```

### Production (Railway Dashboard)

| Variable | Value | Sensitive |
|----------|-------|-----------|
| `BETTER_AUTH_SECRET` | `<shared-secret>` | ✅ Yes |
| `DATABASE_URL` | `postgresql://...?schema=tasks` | ✅ Yes |
| `FRONTEND_URL` | `https://your-app.vercel.app` | ❌ No |
| `PORT` | `8000` (or let Railway assign) | ❌ No |

**Railway Setup Steps**:
1. Go to Railway Dashboard → Your Project → Variables
2. Click "New Variable"
3. Enter variable name and value
4. Mark as "Secret" if contains secrets (masks value in logs)
5. Click "Save"
6. **Redeploy** for changes to take effect

---

## Environment Variable Comparison Matrix

| Variable | Next.js Local | Next.js Prod | FastAPI Local | FastAPI Prod | Shared? |
|----------|---------------|--------------|---------------|--------------|---------|
| `BETTER_AUTH_SECRET` | ✅ Same value | ✅ Same value | ✅ Same value | ✅ Same value | **YES** |
| `BETTER_AUTH_URL` | `localhost:3000` | `vercel.app` | ❌ Not used | ❌ Not used | No |
| `DATABASE_URL` | `?schema=auth` | `?schema=auth` | `?schema=tasks` | `?schema=tasks` | No (different schemas) |
| `NEXT_PUBLIC_API_URL` | `localhost:8000` | `railway.app` | ❌ Not used | ❌ Not used | No |
| `FRONTEND_URL` | ❌ Not used | ❌ Not used | `localhost:3000` | `vercel.app` | No |
| `PORT` | ❌ Not used | ❌ Not used | `8000` | Railway assigned | No |

---

## Database Connection Strings

### Neon PostgreSQL URL Format

```
postgresql://[user]:[password]@[host]/[database]?schema=[schema_name]
```

### Auth Schema (Next.js)

**Local**:
```
DATABASE_URL=postgresql://taskdb_user:password@ep-xyz123.us-east-2.aws.neon.tech/taskdb?schema=auth
```

**Production**:
```
DATABASE_URL=postgresql://taskdb_user:password@ep-xyz123.us-east-2.aws.neon.tech/taskdb?schema=auth
```

**Note**: Same URL for local and production if using same Neon database (recommended for simplicity).

### Tasks Schema (FastAPI)

**Local**:
```
DATABASE_URL=postgresql://taskdb_user:password@ep-xyz123.us-east-2.aws.neon.tech/taskdb?schema=tasks
```

**Production**:
```
DATABASE_URL=postgresql://taskdb_user:password@ep-xyz123.us-east-2.aws.neon.tech/taskdb?schema=tasks
```

---

## .env.example Files

### Next.js (`frontend/.env.example`)

```bash
# Authentication
# Generate with: openssl rand -hex 32
BETTER_AUTH_SECRET=your-secret-key-here

# Auth callback URL
BETTER_AUTH_URL=http://localhost:3000

# Neon PostgreSQL connection (auth schema)
# Get from Neon Dashboard: https://console.neon.tech
DATABASE_URL=postgresql://user:password@host.neon.tech/database?schema=auth

# Backend API base URL
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### FastAPI (`backend/.env.example`)

```bash
# Authentication
# MUST match BETTER_AUTH_SECRET in frontend/.env.local
BETTER_AUTH_SECRET=your-secret-key-here

# Neon PostgreSQL connection (tasks schema)
# Get from Neon Dashboard: https://console.neon.tech
DATABASE_URL=postgresql://user:password@host.neon.tech/database?schema=tasks

# CORS: Frontend origin (local development)
FRONTEND_URL=http://localhost:3000

# Server port (optional, Railway sets PORT env var)
PORT=8000
```

---

## Security Checklist

### Version Control

- [ ] `.env` added to `.gitignore`
- [ ] `.env.local` added to `.gitignore`
- [ ] `.env.example` files exist (without real values)
- [ ] No secrets committed to Git history

### Secret Management

- [ ] `BETTER_AUTH_SECRET` generated securely (min 32 chars)
- [ ] `BETTER_AUTH_SECRET` identical across all services
- [ ] Secrets marked as "Sensitive" in Vercel
- [ ] Secrets marked as "Secret" in Railway
- [ ] Secrets not logged or exposed in error messages

### Database Security

- [ ] DATABASE_URL uses SSL/TLS (Neon requires SSL by default)
- [ ] Database credentials rotated periodically
- [ ] IP allowlist configured (optional, for extra security)
- [ ] Schema separation verified (auth vs tasks)

---

## Troubleshooting

### Common Issues

#### 1. JWT Verification Fails

**Symptom**: Backend returns 401 Unauthorized for valid tokens

**Cause**: `BETTER_AUTH_SECRET` mismatch between services

**Fix**: Verify exact match (no trailing spaces, same case):
```bash
# Check Next.js
grep BETTER_AUTH_SECRET frontend/.env.local

# Check FastAPI
grep BETTER_AUTH_SECRET backend/.env

# Values must be IDENTICAL
```

---

#### 2. CORS Errors in Browser Console

**Symptom**: `Access to fetch at '...' from origin '...' has been blocked by CORS policy`

**Cause**: Frontend URL not in FastAPI CORS allowlist

**Fix**: Update `FRONTEND_URL` in FastAPI `.env`:
```bash
# Local development
FRONTEND_URL=http://localhost:3000

# Production
FRONTEND_URL=https://your-app.vercel.app
```

---

#### 3. Database Connection Fails

**Symptom**: `Error: connect ECONNREFUSED` or `password authentication failed`

**Cause**: Incorrect DATABASE_URL or network issue

**Fix**:
1. Verify URL format: `postgresql://user:pass@host/db?schema=auth`
2. Check schema parameter is present
3. Test connection with psql:
   ```bash
   psql "$DATABASE_URL" -c "SELECT 1"
   ```
4. Verify Neon project is active

---

#### 4. Environment Variables Not Applied

**Symptom**: Service uses default values despite `.env` file

**Cause**: Service started before `.env` loaded, or wrong file location

**Fix**:
- **Next.js**: Restart dev server (`npm run dev`)
- **FastAPI**: Restart uvicorn process
- **Vercel**: Redeploy after adding variables
- **Railway**: Redeploy after adding variables

---

## Validation Checklist

### Local Development

- [ ] `frontend/.env.local` exists with all required variables
- [ ] `backend/.env` exists with all required variables
- [ ] `BETTER_AUTH_SECRET` matches in both files
- [ ] DATABASE_URL includes `?schema=auth` for Next.js
- [ ] DATABASE_URL includes `?schema=tasks` for FastAPI
- [ ] `NEXT_PUBLIC_API_URL` points to `http://localhost:8000`
- [ ] `FRONTEND_URL` points to `http://localhost:3000`

### Production

- [ ] All variables set in Vercel Dashboard
- [ ] All variables set in Railway Dashboard
- [ ] `BETTER_AUTH_SECRET` matches across platforms
- [ ] Variables marked as sensitive where appropriate
- [ ] Redeployed after adding variables
- [ ] Health checks pass in production

---

## Quick Reference Card

```
┌─────────────────────────────────────────────────────────────┐
│  SHARED SECRET (MUST MATCH)                                 │
│  BETTER_AUTH_SECRET=<generate-with-openssl-rand-hex-32>     │
└─────────────────────────────────────────────────────────────┘

┌──────────────────────────────────┬──────────────────────────┐
│  Next.js (.env.local)            │  FastAPI (.env)          │
├──────────────────────────────────┼──────────────────────────┤
│  BETTER_AUTH_SECRET=<shared>     │  BETTER_AUTH_SECRET=<shared>
│  BETTER_AUTH_URL=http://localhost:3000 │ DATABASE_URL=...?schema=tasks
│  DATABASE_URL=...?schema=auth    │  FRONTEND_URL=http://localhost:3000
│  NEXT_PUBLIC_API_URL=http://localhost:8000 │ PORT=8000
└──────────────────────────────────┴──────────────────────────┘

┌──────────────────────────────────┬──────────────────────────┐
│  Next.js (Vercel)                │  FastAPI (Railway)       │
├──────────────────────────────────┼──────────────────────────┤
│  BETTER_AUTH_SECRET=<shared>     │  BETTER_AUTH_SECRET=<shared>
│  BETTER_AUTH_URL=https://...vercel.app │ DATABASE_URL=...?schema=tasks
│  DATABASE_URL=...?schema=auth    │  FRONTEND_URL=https://...vercel.app
│  NEXT_PUBLIC_API_URL=https://...railway.app │ PORT=<auto>
└──────────────────────────────────┴──────────────────────────┘
```

---

**Last Updated**: 2026-04-02  
**Maintained By**: Integration & Deployment Team
