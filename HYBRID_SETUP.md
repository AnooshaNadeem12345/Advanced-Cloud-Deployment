# Hybrid Setup: Backend in Docker, Frontend Local

This setup runs the backend and Redis in Docker while running the frontend locally on your machine. This avoids Windows file locking issues with Node.js.

## Quick Start

### 1. Start Backend + Redis (Docker)

```bash
# Create .env file if you haven't
cp .env.example .env
# Edit .env with your DATABASE_URL and BETTER_AUTH_SECRET

# Start backend and Redis
docker-compose up -d

# View logs
docker-compose logs -f backend
```

### 2. Run Frontend (Local)

Open a new terminal:

```bash
cd frontend

# Install dependencies (if not already done)
npm install --legacy-peer-deps

# Create .env.local
cp .env.example .env.local

# Edit .env.local to ensure it points to Docker backend:
# NEXT_PUBLIC_API_URL=http://localhost:8000
# NEXT_PUBLIC_WEBSOCKET_URL=ws://localhost:8000

# Start frontend
npm run dev
```

### 3. Access Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## What's Running Where

| Service | Location | Port | Purpose |
|---------|----------|------|---------|
| Redis | Docker | 6379 | Event streaming, WebSocket state |
| Backend | Docker | 8000 | FastAPI API server |
| Frontend | Local | 3000 | Next.js dev server |

## Benefits of This Setup

✅ **No Windows file locking issues** - Frontend runs natively on Windows  
✅ **Fast frontend hot reload** - No Docker overhead  
✅ **Backend isolation** - Clean Docker environment  
✅ **Easy debugging** - Frontend runs in your IDE  

## Common Commands

```bash
# Backend (Docker)
docker-compose logs -f backend
docker-compose restart backend
docker-compose exec backend alembic upgrade head

# Frontend (Local)
cd frontend
npm run dev
npm run build
npm run lint

# Stop backend
docker-compose down
```

## Troubleshooting

### Frontend Can't Connect to Backend

Check that `frontend/.env.local` has:
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WEBSOCKET_URL=ws://localhost:8000
```

### Backend Not Starting

```bash
# Check logs
docker-compose logs backend

# Verify .env has DATABASE_URL
cat .env | grep DATABASE_URL

# Restart
docker-compose restart backend
```

### Port Already in Use

```bash
# Check what's using port 8000
netstat -ano | findstr :8000

# Kill process
taskkill /PID <process_id> /F

# Or check port 3000 for frontend
netstat -ano | findstr :3000
```

## Switching to Full Docker Later

When you want to run everything in Docker:
1. Uncomment the frontend service in `docker-compose.full.yml`
2. Run: `docker-compose -f docker-compose.full.yml up -d`
