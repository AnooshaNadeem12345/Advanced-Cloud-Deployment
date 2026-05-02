# Quick Start Guide

**Feature**: 001-integration-deployment  
**Date**: 2026-04-02  
**Purpose**: Get the application running locally in 15 minutes, deploy to production in 30 minutes

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development Setup](#local-development-setup)
3. [Production Deployment](#production-deployment)
4. [Verification](#verification)
5. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software

- **Node.js** 18+ and npm: [Download](https://nodejs.org/)
- **Python** 3.12: [Download](https://www.python.org/downloads/)
- **Git**: [Download](https://git-scm.com/)
- **Neon Account**: Free tier at [console.neon.tech](https://console.neon.tech)

### Optional (for production deployment)

- **Vercel Account**: Free tier at [vercel.com](https://vercel.com)
- **Railway Account**: Free tier at [railway.app](https://railway.app)

### Verify Installation

```bash
# Check Node.js
node --version  # Should show v18.x.x or higher

# Check npm
npm --version  # Should show v9.x.x or higher

# Check Python
python --version  # Should show Python 3.12.x

# Check pip
pip --version  # Should show pip 23.x or higher
```

---

## Local Development Setup

### Step 1: Clone Repository

```bash
git clone <your-repo-url>
cd Hackathone-II
```

**Time**: 1 minute

---

### Step 2: Provision Neon Database

1. Go to [console.neon.tech](https://console.neon.tech)
2. Click "New Project"
3. Enter project name: `task-management-app`
4. Click "Create project"
5. Copy the connection string (looks like):
   ```
   postgresql://user:password@ep-xxx.us-east-2.aws.neon.tech/taskdb?sslmode=require
   ```

**Time**: 2 minutes

---

### Step 3: Configure Environment Variables

#### 3.1 Generate Shared Secret

```bash
# macOS/Linux
openssl rand -hex 32

# Windows (PowerShell)
[System.Web.Security.Membership]::GeneratePassword(64, 0)
```

Copy the output (64-character hex string).

#### 3.2 Setup Frontend (.env.local)

```bash
# Navigate to frontend directory
cd frontend

# Copy example file
cp .env.example .env.local

# Edit .env.local
```

Fill in `.env.local`:
```bash
# Authentication
BETTER_AUTH_SECRET=<paste-your-64-char-secret-here>
BETTER_AUTH_URL=http://localhost:3000

# Database (use the Neon URL, add ?schema=auth)
DATABASE_URL=postgresql://user:password@ep-xxx.us-east-2.aws.neon.tech/taskdb?schema=auth

# Backend API
NEXT_PUBLIC_API_URL=http://localhost:8000
```

#### 3.3 Setup Backend (.env)

```bash
# Navigate to backend directory
cd ../backend

# Copy example file
cp .env.example .env

# Edit .env
```

Fill in `.env`:
```bash
# Authentication (MUST match frontend secret)
BETTER_AUTH_SECRET=<paste-the-same-secret-here>

# Database (use the Neon URL, add ?schema=tasks)
DATABASE_URL=postgresql://user:password@ep-xxx.us-east-2.aws.neon.tech/taskdb?schema=tasks

# CORS
FRONTEND_URL=http://localhost:3000

# Server port
PORT=8000
```

**Time**: 5 minutes

---

### Step 4: Install Dependencies

#### 4.1 Frontend Dependencies

```bash
cd frontend
npm install
```

#### 4.2 Backend Dependencies

```bash
cd ../backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

**Time**: 3 minutes

---

### Step 5: Run Database Migrations

#### 5.1 Backend Migrations (Tasks Schema)

```bash
cd backend
alembic upgrade head
```

Expected output:
```
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> 001, create tasks schema
```

#### 5.2 Frontend Migrations (Auth Schema)

Better Auth auto-migrates on first run (no manual step needed).

**Time**: 2 minutes

---

### Step 6: Start Services

#### 6.1 Start Backend (Terminal 1)

```bash
cd backend

# Activate venv if not already active
# Windows: .\venv\Scripts\Activate.ps1
# macOS/Linux: source venv/bin/activate

# Start FastAPI server
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Expected output:
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

#### 6.2 Start Frontend (Terminal 2)

```bash
cd frontend
npm run dev
```

Expected output:
```
ready - started server on 0.0.0.0:3000, url: http://localhost:3000
```

**Time**: 1 minute

---

### Step 7: Verify Local Setup

#### 7.1 Health Checks

```bash
# Backend health
curl http://localhost:8000/health

# Expected: {"status":"healthy","service":"task-api",...}

# Frontend health (if endpoint exists)
curl http://localhost:3000/api/health
```

#### 7.2 Open Application

Navigate to: [http://localhost:3000](http://localhost:3000)

You should see the login/signup page.

#### 7.3 Run Smoke Tests

1. **Sign Up**: Create account with email/password
2. **Verify**: You're redirected to tasks page
3. **Create Task**: Add a new task with title
4. **View Tasks**: Task appears in list
5. **Toggle Complete**: Mark task as complete
6. **Delete Task**: Remove the task

**Time**: 2 minutes

---

## Production Deployment

### Overview

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Next.js       │     │   FastAPI       │     │   Neon          │
│   Vercel        │────▶│   Railway       │────▶│   PostgreSQL    │
│   (Frontend)    │     │   (Backend)     │     │   (Database)    │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

**Total Time**: 30 minutes

---

### Step 1: Deploy FastAPI Backend to Railway

#### 1.1 Prepare Backend

```bash
# Ensure requirements.txt is up to date
cd backend
pip freeze > requirements.txt

# Verify .env.example exists (without real values)
cat .env.example
```

#### 1.2 Deploy to Railway

1. Go to [railway.app](https://railway.app)
2. Click "New Project"
3. Select "Deploy from GitHub repo"
4. Choose your repository
5. Railway auto-detects Python/FastAPI
6. Click "Deploy"

**Time**: 5 minutes

#### 1.3 Configure Backend Environment

In Railway Dashboard:

1. Go to your project → Variables
2. Add these variables:

| Variable | Value |
|----------|-------|
| `BETTER_AUTH_SECRET` | `<your-64-char-secret>` |
| `DATABASE_URL` | `postgresql://...?schema=tasks` |
| `FRONTEND_URL` | `https://your-app.vercel.app` (add after frontend deploy) |
| `PORT` | `8000` (Railway may auto-assign) |

3. Mark `BETTER_AUTH_SECRET` and `DATABASE_URL` as "Secret"

**Time**: 3 minutes

#### 1.4 Verify Backend Deployment

Railway provides a URL like: `https://your-app-production.up.railway.app`

Test health check:
```bash
curl https://your-app-production.up.railway.app/health
```

Expected: `{"status":"healthy",...}`

**Time**: 2 minutes

---

### Step 2: Deploy Next.js Frontend to Vercel

#### 2.1 Prepare Frontend

```bash
# Ensure package.json is up to date
cd frontend
cat package.json

# Verify .env.example exists
cat .env.example
```

#### 2.2 Deploy to Vercel

1. Go to [vercel.com](https://vercel.com)
2. Click "Add New..." → "Project"
3. Import your Git repository
4. Framework Preset: Next.js (auto-detected)
5. Root Directory: `frontend` (if monorepo)
6. Click "Deploy"

**Time**: 5 minutes

#### 2.3 Configure Frontend Environment

In Vercel Dashboard:

1. Go to Project → Settings → Environment Variables
2. Add these variables:

| Variable | Value |
|----------|-------|
| `BETTER_AUTH_SECRET` | `<same-64-char-secret-as-backend>` |
| `BETTER_AUTH_URL` | `https://your-app.vercel.app` |
| `DATABASE_URL` | `postgresql://...?schema=auth` |
| `NEXT_PUBLIC_API_URL` | `https://your-api-production.up.railway.app` |

3. Mark secrets as "Sensitive"
4. Click "Save"

**Time**: 3 minutes

#### 2.4 Redeploy

Vercel requires redeployment for environment variables to take effect:

1. Go to Deployments
2. Click "Redeploy" on latest deployment
3. Wait for deployment to complete

**Time**: 2 minutes

---

### Step 3: Update Backend CORS

Update Railway `FRONTEND_URL` to production Vercel URL:

1. Go to Railway Dashboard → Variables
2. Update `FRONTEND_URL` to `https://your-app.vercel.app`
3. Railway auto-redeploys

**Time**: 1 minute

---

### Step 4: Verify Production Deployment

#### 4.1 Health Checks

```bash
# Backend
curl https://your-api-production.up.railway.app/health

# Frontend (if endpoint exists)
curl https://your-app.vercel.app/api/health
```

#### 4.2 Open Production App

Navigate to: `https://your-app.vercel.app`

#### 4.3 Run Production Smoke Tests

1. **Sign Up**: Create account
2. **Login**: Verify session persists
3. **Create Task**: Add task
4. **View Tasks**: Verify task appears
5. **Toggle Complete**: Mark complete
6. **Delete Task**: Remove task

**Time**: 5 minutes

---

## Verification

### Local Development Checklist

- [ ] Backend running on `http://localhost:8000`
- [ ] Frontend running on `http://localhost:3000`
- [ ] Health check returns 200 OK
- [ ] Can sign up with email/password
- [ ] Can create tasks
- [ ] Can toggle task completion
- [ ] Can delete tasks
- [ ] Session persists across page refresh

### Production Checklist

- [ ] Backend deployed to Railway
- [ ] Frontend deployed to Vercel
- [ ] Health checks pass (both services)
- [ ] CORS configured correctly (no console errors)
- [ ] Authentication works in production
- [ ] Task CRUD operations work
- [ ] Environment variables set correctly
- [ ] `BETTER_AUTH_SECRET` matches across services

---

## Troubleshooting

### Local Development Issues

#### Problem: "Cannot connect to database"

**Solution**:
1. Verify DATABASE_URL is correct
2. Check schema parameter (`?schema=auth` or `?schema=tasks`)
3. Test connection: `psql "$DATABASE_URL" -c "SELECT 1"`
4. Ensure Neon project is active

---

#### Problem: "CORS error in browser console"

**Solution**:
1. Verify `FRONTEND_URL` in backend `.env` matches frontend URL
2. Restart backend after changing `.env`
3. Check browser console for exact error message

---

#### Problem: "JWT verification failed"

**Solution**:
1. Verify `BETTER_AUTH_SECRET` is identical in both `.env` files
2. Check for trailing spaces or newline characters
3. Regenerate secret and update both files

---

#### Problem: "Module not found" (Frontend)

**Solution**:
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

---

#### Problem: "No module named 'fastapi'" (Backend)

**Solution**:
```bash
cd backend
source venv/bin/activate  # or .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

### Production Issues

#### Problem: Vercel deployment fails

**Solution**:
1. Check Build Logs in Vercel Dashboard
2. Verify `package.json` has correct build script
3. Ensure all dependencies are in `package.json`
4. Check Node.js version compatibility

---

#### Problem: Railway deployment fails

**Solution**:
1. Check Build Logs in Railway Dashboard
2. Verify `requirements.txt` is complete
3. Ensure Python version is 3.12
4. Check `PORT` environment variable is set

---

#### Problem: Production authentication fails

**Solution**:
1. Verify `BETTER_AUTH_SECRET` matches in Vercel and Railway
2. Check `BETTER_AUTH_URL` points to correct Vercel URL
3. Verify `NEXT_PUBLIC_API_URL` points to Railway URL
4. Redeploy both services after fixing

---

## Next Steps

### After Successful Deployment

1. **Custom Domain** (optional):
   - Vercel: Settings → Domains → Add custom domain
   - Railway: Settings → Domains → Add custom domain

2. **Monitoring** (future enhancement):
   - Add logging service (Logtail, Datadog)
   - Add error tracking (Sentry)
   - Add uptime monitoring (UptimeRobot)

3. **CI/CD** (future enhancement):
   - Automated tests on pull requests
   - Automated deployments on merge to main

4. **Database Backups**:
   - Neon provides automatic backups
   - Configure backup retention in Neon Dashboard

---

## Support

### Documentation

- [Neon Docs](https://neon.tech/docs)
- [Vercel Docs](https://vercel.com/docs)
- [Railway Docs](https://docs.railway.app)
- [FastAPI Docs](https://fastapi.tiangolo.com)
- [Next.js Docs](https://nextjs.org/docs)
- [Better Auth Docs](https://better-auth.com)

### Getting Help

- Check [Troubleshooting](#troubleshooting) section
- Review error logs in respective dashboards
- Search GitHub issues for similar problems

---

**Last Updated**: 2026-04-02  
**Estimated Total Time**: 15 minutes (local) / 30 minutes (production)
