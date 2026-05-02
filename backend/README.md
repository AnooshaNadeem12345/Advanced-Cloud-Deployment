# Task Management API

Production-grade, user-isolated REST API for task management with JWT-based authentication.

## Overview

This API enables authenticated users to create, read, update, delete, and toggle completion of personal tasks. All operations enforce user isolation at the service layer with database queries filtered by authenticated user ID.

## Tech Stack

- **Language**: Python 3.12
- **Framework**: FastAPI
- **ORM**: SQLModel (SQLAlchemy + Pydantic)
- **Database**: Neon Serverless PostgreSQL
- **Authentication**: JWT (PyJWT)
- **Testing**: pytest, pytest-asyncio, httpx

## Quick Start

### Prerequisites

- Python 3.12 or higher
- pip (Python package manager)
- Neon Serverless PostgreSQL account and database URL
- Better Auth service running (for JWT token generation)

### Installation

1. **Clone and navigate to the backend directory**:
   ```bash
   git checkout 001-task-api
   cd backend
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   
   Copy the example environment file:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and set:
   ```bash
   # Database
   DATABASE_URL=postgresql://user:password@host.neon.tech/dbname?sslmode=require
   
   # Authentication
   BETTER_AUTH_SECRET=your-shared-secret-key-here
   BETTER_AUTH_URL=http://localhost:3000
   
   # Application
   ENVIRONMENT=development
   DEBUG=true
   ```

5. **Run database migrations**:
   ```bash
   alembic upgrade head
   ```

6. **Start the server**:
   ```bash
   uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
   ```

The API will be available at `http://localhost:8000`.

## Verify Installation

### Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "environment": "development"
}
```

### API Documentation

Open your browser and navigate to:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/api/{user_id}/tasks` | Create a new task |
| `GET` | `/api/{user_id}/tasks` | List all tasks for user |
| `GET` | `/api/{user_id}/tasks/{id}` | Get a specific task |
| `PUT` | `/api/{user_id}/tasks/{id}` | Update a task |
| `DELETE` | `/api/{user_id}/tasks/{id}` | Delete a task |
| `PATCH` | `/api/{user_id}/tasks/{id}/complete` | Toggle task completion |

## Making Your First API Call

### 1. Obtain a JWT Token

Use the Better Auth service to authenticate and get a token:

```bash
curl -X POST http://localhost:3000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123"}'
```

Extract the `access_token` from the response.

### 2. Create a Task

```bash
curl -X POST http://localhost:8000/api/YOUR_USER_ID/tasks \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "title": "My first task",
    "description": "Testing the Task Management API"
  }'
```

### 3. List Your Tasks

```bash
curl http://localhost:8000/api/YOUR_USER_ID/tasks \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 4. Toggle Task Completion

```bash
curl -X PATCH http://localhost:8000/api/YOUR_USER_ID/tasks/TASK_ID/complete \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Running Tests

### Run All Tests

```bash
pytest
```

### Run Specific Test Types

```bash
# Unit tests only
pytest tests/unit/

# Integration tests only
pytest tests/integration/

# Contract tests only
pytest tests/contract/
```

### Run with Coverage

```bash
pytest --cov=src --cov-report=html --cov-report=term-missing
```

Open `htmlcov/index.html` to view the coverage report.

## Project Structure

```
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
│   │   ├── security.py      # JWT verification utilities
│   │   └── database.py      # Database connection setup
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

## Architecture

The API follows a layered architecture:

```
Routes (api/routes.py)
    ↓
Services (services/task_service.py)
    ↓
Repositories (repositories/task_repository.py)
    ↓
Database (Neon PostgreSQL)
```

### Key Principles

1. **User Ownership Enforcement**: All database queries filter by `user_id` to ensure users can only access their own data.

2. **JWT Authentication**: All protected endpoints require a valid JWT token in the `Authorization: Bearer <token>` header.

3. **Standardized Responses**: All endpoints return responses in the format:
   ```json
   {
     "success": true,
     "data": { ... },
     "error": null,
     "timestamp": "2024-01-01T00:00:00Z"
   }
   ```

4. **Async/Await**: All database operations use async patterns for optimal performance.

## Common Issues

### Database Connection Error

**Error**: `could not connect to server`

**Solution**:
- Verify `DATABASE_URL` in `.env` is correct
- Ensure SSL mode is set: `?sslmode=require`
- Check network connectivity to Neon

### JWT Verification Failed

**Error**: `401 Unauthorized - Invalid token`

**Solution**:
- Ensure `BETTER_AUTH_SECRET` matches the auth service
- Check token hasn't expired (max 7 days)
- Verify token format: `Bearer <token>`

### User ID Mismatch

**Error**: `403 Forbidden - user ID mismatch`

**Solution**:
- The `user_id` in the URL must match the `user_id` claim in your JWT token
- Example: If token contains `user_id: "abc-123"`, URL must be `/api/abc-123/tasks`

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | Neon PostgreSQL connection string | Required |
| `BETTER_AUTH_SECRET` | JWT signing secret | Required |
| `BETTER_AUTH_URL` | Better Auth service URL | Required |
| `ENVIRONMENT` | Environment name | `development` |
| `DEBUG` | Enable debug logging | `false` |

## Security

- JWT tokens are verified on every request
- User isolation is enforced at both the API and database layers
- Security events are logged for audit purposes
- CORS is restricted in production environments

## License

Internal use only.

## Support

For issues or questions:
- Check the specification: `specs/001-task-api/spec.md`
- Review the implementation plan: `specs/001-task-api/plan.md`
- Consult the constitution: `.specify/memory/constitution.md`
