# Task Management Application

A full-stack task management application with advanced features including due dates, reminders, priorities, tags, recurring tasks, and real-time synchronization.

## Features

### ✅ Implemented (MVP)
- **Core Task Management**: Create, read, update, delete tasks
- **Due Dates**: Set deadlines on tasks
- **Reminders**: Multi-channel notifications (in-app, email, push)
  - Relative offsets (e.g., "1 day before", "2 hours before")
  - Automatic delivery via background jobs
  - Snooze functionality
- **Real-Time Updates**: WebSocket-based synchronization across devices
- **Event-Driven Architecture**: Redis Streams for scalable event processing
- **Background Jobs**: APScheduler for reminder delivery
- **AI Chatbot**: Natural language task management (optional)

### 🚧 In Progress
- Priorities and tags
- Recurring tasks
- Advanced search and filtering
- Saved filter views

## Tech Stack

**Backend:**
- FastAPI (Python 3.12)
- PostgreSQL (Neon Serverless)
- Redis (event streaming, WebSocket state)
- SQLModel (ORM)
- APScheduler (background jobs)
- Socket.IO (WebSocket)

**Frontend:**
- Next.js 16
- React 19
- TypeScript
- Tailwind CSS
- Socket.IO Client

## Quick Start with Docker (Recommended)

### 1. Prerequisites
- Docker Desktop installed
- Neon PostgreSQL database (free tier: https://neon.tech)

### 2. Setup

```bash
# Clone and navigate to project
cd noe

# Create environment file
cp .env.example .env

# Edit .env with your configuration:
# - DATABASE_URL (from Neon)
# - BETTER_AUTH_SECRET (generate with: openssl rand -hex 32)
# - (Optional) SENDGRID_API_KEY for email reminders

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f
```

### 3. Access

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### 4. Stop

```bash
docker-compose down
```

See [README_DOCKER.md](./README_DOCKER.md) for detailed Docker documentation.

## Manual Setup (Without Docker)

### Prerequisites
- Python 3.12+
- Node.js 20+
- PostgreSQL (Neon or local)
- Redis

### Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your DATABASE_URL and other settings

# Run migrations
alembic upgrade head

# Start server
uvicorn src.main:app --reload
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install --legacy-peer-deps

# Configure environment
cp .env.example .env.local
# Edit .env.local with your settings

# Start dev server
npm run dev
```

### Redis Setup

```bash
# Docker
docker run -d -p 6379:6379 redis:7-alpine

# Or install locally
# Windows: choco install redis-64
# Linux: sudo apt-get install redis-server
```

## Project Structure

```
noe/
├── backend/                 # FastAPI backend
│   ├── src/
│   │   ├── api/            # API routes
│   │   ├── models/         # SQLModel entities
│   │   ├── repositories/   # Data access layer
│   │   ├── services/       # Business logic
│   │   ├── events/         # Event publishing/consumption
│   │   ├── websocket/      # WebSocket management
│   │   ├── background/     # Background jobs
│   │   └── mcp/            # AI chatbot tools
│   ├── alembic/            # Database migrations
│   └── tests/              # Tests
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── app/           # Next.js app router
│   │   ├── components/    # React components
│   │   ├── hooks/         # Custom hooks
│   │   ├── lib/           # Utilities
│   │   └── types/         # TypeScript types
├── specs/                  # Feature specifications
│   └── 005-advanced-task-features/
│       ├── spec.md        # Requirements
│       ├── plan.md        # Implementation plan
│       ├── tasks.md       # Task breakdown
│       └── data-model.md  # Database schema
├── docker-compose.yml      # Docker Compose configuration
└── .env.example           # Environment template
```

## API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Key Endpoints

### Tasks
- `GET /api/{user_id}/tasks` - List all tasks
- `POST /api/{user_id}/tasks` - Create task
- `PUT /api/{user_id}/tasks/{task_id}` - Update task
- `DELETE /api/{user_id}/tasks/{task_id}` - Delete task
- `PATCH /api/{user_id}/tasks/{task_id}/complete` - Toggle completion
- `PATCH /api/{user_id}/tasks/{task_id}/due-date` - Set due date

### Reminders
- `POST /api/{user_id}/tasks/{task_id}/reminders` - Add reminder
- `GET /api/{user_id}/tasks/{task_id}/reminders` - List reminders
- `DELETE /api/{user_id}/tasks/{task_id}/reminders/{reminder_id}` - Delete reminder
- `PATCH /api/{user_id}/tasks/{task_id}/reminders/{reminder_id}/snooze` - Snooze reminder

## Development

### Running Tests

```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

### Database Migrations

```bash
cd backend

# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Viewing Logs

```bash
# Docker
docker-compose logs -f backend
docker-compose logs -f frontend

# Manual
# Backend logs to console
# Frontend logs to console
```

## Troubleshooting

### Windows Node.js File Locking Error

If you see garbage collection errors when running `npm install`:
- **Solution**: Use Docker (recommended) - avoids Windows file locking
- **Alternative**: Close VS Code, stop all Node processes, then retry

### Database Connection Failed

- Verify `DATABASE_URL` in `.env` is correct
- Check Neon dashboard for connection string
- Ensure database is not paused (Neon auto-pauses after inactivity)

### Redis Connection Failed

```bash
# Check if Redis is running
redis-cli ping
# Should return: PONG

# Start Redis
docker run -d -p 6379:6379 redis:7-alpine
```

### Port Already in Use

```bash
# Find process using port
netstat -ano | findstr :8000

# Kill process (Windows)
taskkill /PID <process_id> /F

# Or change port in docker-compose.yml
```

## Documentation

- [Docker Setup Guide](./DOCKER_SETUP.md) - Detailed Docker documentation
- [Docker Quick Start](./DOCKER_QUICKSTART.md) - Quick reference
- [Feature Specification](./specs/005-advanced-task-features/spec.md) - Requirements
- [Implementation Plan](./specs/005-advanced-task-features/plan.md) - Architecture
- [API Contracts](./specs/005-advanced-task-features/contracts/) - API specifications

## Contributing

1. Create a feature branch
2. Make your changes
3. Run tests
4. Submit a pull request

## License

MIT

## Support

For issues and questions:
- Check documentation in `specs/` directory
- Review API docs at http://localhost:8000/docs
- Check Docker logs: `docker-compose logs -f`
