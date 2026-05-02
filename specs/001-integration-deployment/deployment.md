# Deployment Guide

**Feature**: 001-integration-deployment  
**Date**: 2026-04-02  
**Purpose**: Step-by-step production deployment instructions for FastAPI (Railway) and Next.js (Vercel)

---

## Overview

This guide covers:
1. Neon database provisioning
2. FastAPI backend deployment to Railway
3. Next.js frontend deployment to Vercel
4. Environment configuration
5. Verification and smoke testing

**Deployment Architecture**:
```
┌─────────────────────────────────────────────────────────────┐
│                      Production Environment                 │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐      ┌──────────────┐      ┌──────────┐ │
│  │   Next.js    │      │   FastAPI    │      │   Neon   │ │
│  │   Vercel     │─────▶│   Railway    │─────▶│   Neon   │ │
│  │  (Frontend)  │      │   (Backend)  │      │  (DB)    │ │
│  └──────────────┘      └──────────────┘      └──────────┘ │
│         │                     │                     │       │
│         │ BETTER_AUTH_URL     │ DATABASE_URL        │       │
│         │ NEXT_PUBLIC_API_URL │ (tasks schema)      │       │
│         │ DATABASE_URL        │                     │       │
│         │ (auth schema)       │                     │       │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## Prerequisites

### Accounts Required

- [ ] **Neon** account (free tier): [console.neon.tech](https://console.neon.tech)
- [ ] **Railway** account (free tier): [railway.app](https://railway.app)
- [ ] **Vercel** account (free tier): [vercel.com](https://vercel.com)
- [ ] **GitHub** account: [github.com](https://github.com)

### Repository Setup

- [ ] Code pushed to GitHub repository
- [ ] `backend/.env.example` exists (without real secrets)
- [ ] `frontend/.env.example` exists (without real secrets)
- [ ] `backend/requirements.txt` is up to date
- [ ] `frontend/package.json` is up to date

---

## Step 1: Provision Neon Database

### 1.1 Create Neon Project

1. Navigate to [console.neon.tech](https://console.neon.tech)
2. Click **"New Project"**
3. Enter project name: `task-management-prod`
4. Choose region (closest to your users):
   - US East (N. Virginia) - Recommended for US
   - EU (Frankfurt) - Recommended for Europe
   - Asia Pacific (Singapore) - Recommended for Asia
5. Click **"Create project"**

### 1.2 Get Connection String

1. In Neon Dashboard, click your project
2. Click **"Connection Details"**
3. Copy the connection string (looks like):
   ```
   postgresql://taskdb_user:abc123xyz@ep-xyz123.us-east-2.aws.neon.tech/taskdb?sslmode=require
   ```

### 1.3 Create Schemas

Neon automatically creates the `public` schema. We need two additional schemas:

**Option A: Using Neon SQL Editor** (Recommended)

1. Click **"SQL Editor"** in Neon Dashboard
2. Run this SQL:
   ```sql
   -- Create auth schema
   CREATE SCHEMA IF NOT EXISTS auth;

   -- Create tasks schema
   CREATE SCHEMA IF NOT EXISTS tasks;

   -- Verify schemas created
   SELECT schema_name 
   FROM information_schema.schemata 
   WHERE schema_name IN ('auth', 'tasks');
   ```

**Option B: Using psql CLI**

```bash
psql "postgresql://user:pass@host/db?sslmode=require" -c "CREATE SCHEMA IF NOT EXISTS auth;"
psql "postgresql://user:pass@host/db?sslmode=require" -c "CREATE SCHEMA IF NOT EXISTS tasks;"
```

### 1.4 Verify Schema Access

```sql
-- List tables in auth schema (should be empty initially)
SELECT table_name FROM information_schema.tables WHERE table_schema = 'auth';

-- List tables in tasks schema (should be empty initially)
SELECT table_name FROM information_schema.tables WHERE table_schema = 'tasks';
```

### 1.5 Prepare Connection Strings

You'll need two connection strings (same credentials, different schemas):

**For Next.js (Auth Schema)**:
```
DATABASE_URL=postgresql://user:pass@host/db?schema=auth
```

**For FastAPI (Tasks Schema)**:
```
DATABASE_URL=postgresql://user:pass@host/db?schema=tasks
```

**Note**: Replace the base URL with your actual Neon connection string, but keep the schema parameter.

---

## Step 2: Generate Shared Secret

### 2.1 Generate BETTER_AUTH_SECRET

```bash
# macOS/Linux
openssl rand -hex 32

# Windows (PowerShell)
[System.Web.Security.Membership]::GeneratePassword(64, 0)

# Online tool (less secure): https://generate-secret.vercel.app/32
```

**Copy the output** - this is your 64-character hex secret.

Example: `a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6a7b8c9d0`

### 2.2 Security Best Practices

- ✅ Store secret securely (password manager recommended)
- ✅ Never commit to Git
- ✅ Use same secret in both services
- ❌ Don't use predictable values
- ❌ Don't share via insecure channels

---

## Step 3: Deploy FastAPI Backend to Railway

### 3.1 Prepare Backend for Deployment

Ensure your backend has these files:

**`backend/requirements.txt`**:
```
fastapi==0.109.0
uvicorn[standard]==0.27.0
sqlmodel==0.0.14
psycopg2-binary==2.9.9
python-jose[cryptography]==3.3.0
python-dotenv==1.0.0
alembic==1.13.1
```

**`backend/.env.example`** (template, no real values):
```bash
BETTER_AUTH_SECRET=your-secret-key-here
DATABASE_URL=postgresql://user:password@host/db?schema=tasks
FRONTEND_URL=http://localhost:3000
PORT=8000
```

### 3.2 Deploy to Railway

1. Navigate to [railway.app](https://railway.app)
2. Click **"New Project"**
3. Select **"Deploy from GitHub repo"**
4. Authorize Railway to access GitHub (if prompted)
5. Choose your repository from the list
6. Railway auto-detects Python/FastAPI
7. Click **"Deploy"**

**Deployment Time**: 3-5 minutes

### 3.3 Configure Environment Variables

1. In Railway Dashboard, click your project
2. Go to **"Variables"** tab
3. Click **"New Variable"** for each:

| Variable | Value | Secret? |
|----------|-------|---------|
| `BETTER_AUTH_SECRET` | `<your-64-char-secret>` | ✅ Yes |
| `DATABASE_URL` | `postgresql://...?schema=tasks` | ✅ Yes |
| `FRONTEND_URL` | `http://localhost:3000` (update after frontend deploy) | ❌ No |
| `PORT` | `8000` | ❌ No |

**To mark as secret**: Click the lock icon next to the variable.

### 3.4 Configure Root Directory (if monorepo)

If your repository has both `frontend/` and `backend/`:

1. Go to **"Settings"** tab
2. Find **"Root Directory"**
3. Click **"Edit"**
4. Enter: `backend`
5. Click **"Save"**

### 3.5 Verify Backend Deployment

1. Railway provides a URL like:
   ```
   https://your-project-production.up.railway.app
   ```

2. Test health check:
   ```bash
   curl https://your-project-production.up.railway.app/health
   ```

3. Expected response:
   ```json
   {
     "status": "healthy",
     "service": "task-api",
     "timestamp": "2026-04-02T12:00:00Z"
   }
   ```

4. Copy the Railway URL for later use.

---

## Step 4: Deploy Next.js Frontend to Vercel

### 4.1 Prepare Frontend for Deployment

Ensure your frontend has these files:

**`frontend/package.json`** (relevant scripts):
```json
{
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start"
  }
}
```

**`frontend/.env.example`** (template, no real values):
```bash
BETTER_AUTH_SECRET=your-secret-key-here
BETTER_AUTH_URL=http://localhost:3000
DATABASE_URL=postgresql://user:password@host/db?schema=auth
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 4.2 Deploy to Vercel

1. Navigate to [vercel.com](https://vercel.com)
2. Click **"Add New..."** → **"Project"**
3. Import your Git repository:
   - Click **"Continue with GitHub"**
   - Select your repository
4. Configure project:
   - **Framework Preset**: Next.js (auto-detected)
   - **Root Directory**: If monorepo, click "Edit" and enter `frontend`
   - **Build Command**: `npm run build` (auto-filled)
   - **Output Directory**: `.next` (auto-filled)
5. Click **"Deploy"**

**Deployment Time**: 3-5 minutes

### 4.3 Configure Environment Variables

1. In Vercel Dashboard, click your project
2. Go to **"Settings"** → **"Environment Variables"**
3. Click **"Add New"** for each:

| Variable | Value | Environments | Sensitive? |
|----------|-------|--------------|------------|
| `BETTER_AUTH_SECRET` | `<same-64-char-secret-as-backend>` | Preview, Development, Production | ✅ Yes |
| `BETTER_AUTH_URL` | `https://your-app.vercel.app` | Preview, Development, Production | ❌ No |
| `DATABASE_URL` | `postgresql://...?schema=auth` | Preview, Development, Production | ✅ Yes |
| `NEXT_PUBLIC_API_URL` | `https://your-api-production.up.railway.app` | Preview, Development, Production | ❌ No |

**To mark as sensitive**: Toggle "Sensitive" switch (hides value from logs).

### 4.4 Update FRONTEND_URL on Backend

After Vercel deployment completes:

1. Copy your Vercel URL (e.g., `https://task-app-xyz.vercel.app`)
2. Go to Railway Dashboard → Backend project → Variables
3. Update `FRONTEND_URL` to your Vercel URL:
   ```
   FRONTEND_URL=https://task-app-xyz.vercel.app
   ```
4. Railway auto-redeploys with new CORS setting

### 4.5 Redeploy Frontend

Vercel requires redeployment for environment variables to take effect:

1. Go to **"Deployments"** tab
2. Click the three dots (⋮) on latest deployment
3. Click **"Redeploy"**
4. Wait for deployment to complete (2-3 minutes)

---

## Step 5: Verify Production Deployment

### 5.1 Health Check Verification

```bash
# Backend health
curl https://your-api-production.up.railway.app/health

# Expected: {"status":"healthy",...}

# Frontend (if health endpoint exists)
curl https://your-app.vercel.app/api/health
```

### 5.2 Browser Verification

1. Open production URL: `https://your-app.vercel.app`
2. Open browser DevTools (F12)
3. Check Console for errors (should be none)
4. Check Network tab for failed requests (should be none)

### 5.3 Smoke Test Sequence

Perform these tests in order:

#### Test 1: Sign Up
1. Navigate to signup page
2. Enter email: `test@example.com`
3. Enter password: `TestPassword123!`
4. Click "Sign Up"
5. **Expected**: Redirected to tasks page

#### Test 2: Session Persistence
1. Refresh the page (F5)
2. **Expected**: Still logged in, no redirect to login

#### Test 3: Create Task
1. Click "New Task" or "Create Task"
2. Enter title: "Production Test Task"
3. Enter description: "Testing production deployment"
4. Click "Create"
5. **Expected**: Task appears in task list

#### Test 4: View Tasks
1. Navigate away from tasks page
2. Return to tasks page
3. **Expected**: Task still visible

#### Test 5: Toggle Completion
1. Click checkbox or "Complete" button on task
2. **Expected**: Task visually marked as complete
3. Refresh page
4. **Expected**: Completion status persists

#### Test 6: Delete Task
1. Click "Delete" on task
2. Confirm deletion
3. **Expected**: Task removed from list

### 5.4 Security Verification

#### Test 7: Authentication Required
1. Open incognito/private window
2. Navigate to tasks page directly
3. **Expected**: Redirected to login page

#### Test 8: JWT Verification
1. In browser DevTools → Network tab
2. Find API request to backend
3. Check `Authorization` header: `Bearer <token>`
4. **Expected**: Token present on all authenticated requests

---

## Step 6: Post-Deployment Configuration

### 6.1 Custom Domain (Optional)

#### Vercel Custom Domain

1. Go to Vercel Dashboard → Project → Settings → Domains
2. Enter your domain: `yourdomain.com`
3. Click **"Add"**
4. Update DNS records at your domain registrar:
   - Type: `A` or `CNAME`
   - Value: Provided by Vercel
5. Wait for DNS propagation (up to 48 hours)

#### Railway Custom Domain

1. Go to Railway Dashboard → Project → Settings → Domains
2. Click **"Add Custom Domain"**
3. Enter your domain: `api.yourdomain.com`
4. Update DNS records at your domain registrar
5. Railway provides SSL certificate automatically

### 6.2 Update Environment Variables

After adding custom domains:

1. Update `NEXT_PUBLIC_API_URL` in Vercel to use custom backend domain
2. Update `FRONTEND_URL` in Railway to use custom frontend domain
3. Redeploy both services

---

## Deployment Checklist

### Pre-Deployment

- [ ] Neon account created
- [ ] Railway account created
- [ ] Vercel account created
- [ ] Code pushed to GitHub
- [ ] `.env.example` files exist (without secrets)
- [ ] `requirements.txt` up to date
- [ ] `package.json` up to date

### Database Setup

- [ ] Neon project created
- [ ] `auth` schema created
- [ ] `tasks` schema created
- [ ] Connection strings copied
- [ ] BETTER_AUTH_SECRET generated

### Backend Deployment

- [ ] Deployed to Railway
- [ ] Environment variables set
- [ ] Secrets marked as "Secret"
- [ ] Health check passes
- [ ] Railway URL copied

### Frontend Deployment

- [ ] Deployed to Vercel
- [ ] Environment variables set
- [ ] Secrets marked as "Sensitive"
- [ ] `BETTER_AUTH_SECRET` matches backend
- [ ] `NEXT_PUBLIC_API_URL` points to Railway
- [ ] Redeployed after adding variables
- [ ] Vercel URL copied

### CORS Configuration

- [ ] `FRONTEND_URL` updated in Railway to Vercel URL
- [ ] Backend redeployed with CORS update
- [ ] No CORS errors in browser console

### Verification

- [ ] Health checks pass (both services)
- [ ] Sign up works
- [ ] Login works
- [ ] Session persists
- [ ] Create task works
- [ ] View tasks works
- [ ] Toggle completion works
- [ ] Delete task works
- [ ] Authentication required for protected routes

---

## Troubleshooting

### Issue: Backend deployment fails on Railway

**Symptoms**: Build fails, logs show Python errors

**Solutions**:
1. Check `requirements.txt` format (one package per line)
2. Verify Python version is 3.12
3. Check build logs for specific error
4. Ensure `src/main.py` exists and is importable

---

### Issue: Frontend deployment fails on Vercel

**Symptoms**: Build fails, logs show Node.js errors

**Solutions**:
1. Check `package.json` has `"build": "next build"` script
2. Verify Node.js version (18+)
3. Check build logs for specific error
4. Ensure all imports resolve correctly

---

### Issue: CORS errors in production

**Symptoms**: Browser console shows "Access to fetch blocked by CORS policy"

**Solutions**:
1. Verify `FRONTEND_URL` in Railway matches Vercel URL exactly
2. Check for trailing slashes (`https://app.vercel.app` not `https://app.vercel.app/`)
3. Redeploy backend after updating `FRONTEND_URL`
4. Clear browser cache and retry

---

### Issue: Authentication fails in production

**Symptoms**: Login returns 401, or session doesn't persist

**Solutions**:
1. Verify `BETTER_AUTH_SECRET` is identical in Vercel and Railway
2. Check `BETTER_AUTH_URL` points to Vercel URL
3. Verify `NEXT_PUBLIC_API_URL` points to Railway URL
4. Redeploy both services after fixing

---

### Issue: Database connection fails

**Symptoms**: 500 errors, logs show "cannot connect to database"

**Solutions**:
1. Verify `DATABASE_URL` includes `?schema=auth` or `?schema=tasks`
2. Check Neon project is active (not suspended)
3. Test connection string locally with psql
4. Ensure SSL mode is set (`sslmode=require`)

---

### Issue: Tasks not appearing after creation

**Symptoms**: Task creation returns 201, but list is empty

**Solutions**:
1. Check browser console for JavaScript errors
2. Verify API response includes task data
3. Check frontend state management (React Query, SWR, etc.)
4. Verify user ID in API calls matches authenticated user

---

## Rollback Procedures

### Rollback Frontend (Vercel)

1. Go to Vercel Dashboard → Project → Deployments
2. Find previous successful deployment
3. Click three dots (⋮) → **"Rollback"**
4. Confirm rollback

**Effect**: Instant rollback to previous version (no downtime)

### Rollback Backend (Railway)

1. Go to Railway Dashboard → Project → Deployments
2. Find previous successful deployment
3. Click three dots (⋮) → **"Redeploy"**
4. Confirm redeployment

**Effect**: Backend reverts to previous commit/version

### Database Rollback (Neon)

For schema changes:
1. Use Neon's branching feature for safe testing
2. If migration fails, restore from backup
3. Neon provides point-in-time recovery

---

## Monitoring & Maintenance

### Daily Checks

- [ ] Health checks return 200 OK
- [ ] No errors in Vercel Function Logs
- [ ] No errors in Railway Logs
- [ ] Database connections healthy

### Weekly Tasks

- [ ] Review error logs
- [ ] Check database size (Neon Dashboard)
- [ ] Monitor deployment frequency
- [ ] Review user feedback

### Monthly Maintenance

- [ ] Update dependencies (security patches)
- [ ] Review and rotate secrets (if needed)
- [ ] Check SSL certificate expiration
- [ ] Review database backups

---

## Support Resources

### Documentation

- [Neon Docs](https://neon.tech/docs)
- [Vercel Docs](https://vercel.com/docs)
- [Railway Docs](https://docs.railway.app)
- [FastAPI Deployment Docs](https://fastapi.tiangolo.com/deployment/)
- [Next.js Deployment Docs](https://nextjs.org/docs/deployment)

### Status Pages

- [Neon Status](https://status.neon.tech)
- [Vercel Status](https://www.vercel-status.com)
- [Railway Status](https://status.railway.app)

---

**Last Updated**: 2026-04-02  
**Estimated Deployment Time**: 30-45 minutes  
**Difficulty**: Intermediate
