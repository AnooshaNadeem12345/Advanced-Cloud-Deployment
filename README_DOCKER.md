# Quick Start with Docker Compose

## Prerequisites
- Docker Desktop installed and running
- `.env` file configured

## Setup (One-Time)

```bash
# 1. Create environment file
cp .env.example .env

# 2. Edit .env with your configuration
# - Add your Neon DATABASE_URL
# - Generate BETTER_AUTH_SECRET: openssl rand -hex 32
# - (Optional) Add SENDGRID_API_KEY for email reminders

# 3. Start all services
docker-compose up -d

# 4. View logs
docker-compose logs -f
```

## Access Your Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## Common Commands

```bash
# View logs
docker-compose logs -f

# Restart a service
docker-compose restart backend

# Stop everything
docker-compose down

# Rebuild after changes
docker-compose up -d --build
```

## Why Docker Solves Your Error

The Node.js garbage collection error you're seeing is caused by:
1. Windows file locking (node_modules locked by VS Code/terminal)
2. Dependency conflicts with React 19

Docker fixes both:
- ✅ No Windows file locking issues
- ✅ Clean isolated environment
- ✅ Consistent across all machines
- ✅ Hot reload still works

## Troubleshooting

If ports are already in use:
```bash
# Check what's using port 3000
netstat -ano | findstr :3000

# Kill the process
taskkill /PID <process_id> /F
```

Then restart Docker Compose:
```bash
docker-compose down
docker-compose up -d
```
