# Docker Compose Setup Guide

This guide explains how to run the Task Management application locally using Docker Compose.

## Prerequisites

- Docker Desktop installed (includes Docker Compose)
- `.env` file configured in the root directory

## Quick Start

### 1. Create Environment File

Create a `.env` file in the root directory:

```bash
# Copy from backend/.env.example
cp backend/.env.example .env
```

Edit `.env` with your configuration:

```bash
# Database - Choose ONE option:

# Option A: Use Neon Serverless PostgreSQL (recommended for development)
DATABASE_URL=postgresql://user:password@host.neon.tech/dbname?sslmode=require

# Option B: Use local PostgreSQL (uncomment postgres service in docker-compose.yml)
# DATABASE_URL=postgresql://taskuser:taskpass@postgres:5432/taskmanager

# Better Auth (generate with: openssl rand -hex 32)
BETTER_AUTH_SECRET=your-super-secret-key-change-in-production
BETTER_AUTH_URL=http://localhost:3000

# Environment
ENVIRONMENT=development
DEBUG=true
FRONTEND_URL=http://localhost:3000

# Advanced Features
ENABLE_BACKGROUND_JOBS=true
ENABLE_REALTIME_EVENTS=true

# Optional: Email notifications
SENDGRID_API_KEY=your-sendgrid-api-key
SENDGRID_FROM_EMAIL=noreply@taskmanager.com

# Optional: AI Chatbot
OPENROUTER_API_KEY=your-openrouter-api-key
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
```

### 2. Start All Services

```bash
# Start all services in detached mode
docker-compose up -d

# View logs
docker-compose logs -f

# View logs for specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f redis
```

### 3. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### 4. Stop Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (WARNING: deletes data)
docker-compose down -v
```

## Service Details

### Redis
- **Port**: 6379
- **Purpose**: Event streaming, WebSocket state, background jobs
- **Data**: Persisted in `redis_data` volume

### Backend (FastAPI)
- **Port**: 8000
- **Features**:
  - Automatic database migrations on startup
  - Hot reload enabled (code changes reflect immediately)
  - Background job scheduler for reminders
  - WebSocket support for real-time updates

### Frontend (Next.js)
- **Port**: 3000
- **Features**:
  - Hot reload enabled
  - Connects to backend at http://localhost:8000

## Using Local PostgreSQL (Optional)

If you want a fully local setup instead of Neon:

1. **Uncomment PostgreSQL service** in `docker-compose.yml`:
   ```yaml
   postgres:
     image: postgres:16-alpine
     # ... (uncomment entire service)
   ```

2. **Update DATABASE_URL** in `.env`:
   ```bash
   DATABASE_URL=postgresql://taskuser:taskpass@postgres:5432/taskmanager
   ```

3. **Uncomment postgres dependency** in backend service:
   ```yaml
   depends_on:
     postgres:
       condition: service_healthy
   ```

4. **Restart services**:
   ```bash
   docker-compose down
   docker-compose up -d
   ```

## Development Workflow

### Code Changes
- **Backend**: Changes to `backend/src/` are automatically reloaded
- **Frontend**: Changes to `frontend/src/` are automatically reloaded
- **No rebuild needed** for code changes

### Database Migrations

```bash
# Create a new migration
docker-compose exec backend alembic revision --autogenerate -m "description"

# Run migrations
docker-compose exec backend alembic upgrade head

# Rollback migration
docker-compose exec backend alembic downgrade -1
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f redis

# Last 100 lines
docker-compose logs --tail=100 backend
```

### Access Service Shell

```bash
# Backend shell
docker-compose exec backend bash

# Frontend shell
docker-compose exec frontend sh

# Redis CLI
docker-compose exec redis redis-cli
```

### Rebuild Services

```bash
# Rebuild all services
docker-compose build

# Rebuild specific service
docker-compose build backend

# Rebuild and restart
docker-compose up -d --build
```

## Troubleshooting

### Port Already in Use

If ports 3000, 8000, or 6379 are already in use:

```bash
# Check what's using the port
netstat -ano | findstr :8000

# Kill the process (Windows)
taskkill /PID <process_id> /F

# Or change ports in docker-compose.yml
ports:
  - "8001:8000"  # Map to different host port
```

### Database Connection Issues

```bash
# Check if Redis is running
docker-compose exec redis redis-cli ping
# Should return: PONG

# Check backend logs
docker-compose logs backend

# Verify DATABASE_URL is correct
docker-compose exec backend env | grep DATABASE_URL
```

### Backend Not Starting

```bash
# Check logs
docker-compose logs backend

# Common issues:
# 1. DATABASE_URL not set or invalid
# 2. Redis not running
# 3. Port 8000 already in use

# Restart backend
docker-compose restart backend
```

### Frontend Not Starting

```bash
# Check logs
docker-compose logs frontend

# Common issues:
# 1. npm install failed
# 2. Port 3000 already in use
# 3. Backend not accessible

# Rebuild frontend
docker-compose build frontend
docker-compose up -d frontend
```

### Clear Everything and Start Fresh

```bash
# Stop all services
docker-compose down

# Remove volumes (WARNING: deletes all data)
docker-compose down -v

# Remove images
docker-compose down --rmi all

# Rebuild and start
docker-compose up -d --build
```

## Production Deployment

For production, create a separate `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    command: uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4
    environment:
      ENVIRONMENT: production
      DEBUG: false
    # Remove volume mounts (no hot reload)

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    command: npm run build && npm start
    environment:
      ENVIRONMENT: production
      DEBUG: false
```

Run with:
```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## Health Checks

All services include health checks:

```bash
# Check service health
docker-compose ps

# Should show "healthy" status for all services
```

## Next Steps

1. Start services: `docker-compose up -d`
2. Check logs: `docker-compose logs -f`
3. Access frontend: http://localhost:3000
4. Access API docs: http://localhost:8000/docs
5. Test reminder functionality (requires SENDGRID_API_KEY)
6. Test real-time updates (open app in two browser tabs)
