# Quickstart: Task Management API

**Feature**: Task Management REST API
**Branch**: `001-task-api`
**Date**: 2026-03-01

---

## Overview

This guide helps you quickly set up and run the Task Management API locally for development and testing.

---

## Prerequisites

- Python 3.12 or higher
- pip (Python package manager)
- Neon Serverless PostgreSQL account and database URL
- Better Auth service running (for JWT token generation)

---

## Installation

### 1. Clone and Navigate

```bash
git checkout 001-task-api
cd backend
```

### 2. Create Virtual Environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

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

### 5. Run Database Migrations

```bash
alembic upgrade head
```

### 6. Start the Server

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`.

---

## Verify Installation

### Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "success": true,
  "data": { "status": "healthy" },
  "error": null
}
```

### API Documentation

Open your browser and navigate to:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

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

---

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

---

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

---

## Project Structure

```
backend/
├── src/
│   ├── api/           # Routes and dependencies
│   ├── models/        # SQLModel entities
│   ├── services/      # Business logic
│   ├── repositories/  # Database access
│   ├── schemas/       # Pydantic schemas
│   ├── core/          # Configuration, security
│   └── main.py        # App entry point
├── tests/
│   ├── unit/
│   ├── integration/
│   └── contract/
├── alembic/           # Database migrations
├── requirements.txt
├── .env.example
└── pytest.ini
```

---

## Next Steps

1. Review the API specification: `/specs/001-task-api/spec.md`
2. Explore the OpenAPI contract: `/specs/001-task-api/contracts/openapi.yaml`
3. Run the test suite to verify everything works
4. Start implementing new features following the layered architecture

---

## Support

For issues or questions:
- Check the specification: `specs/001-task-api/spec.md`
- Review the implementation plan: `specs/001-task-api/plan.md`
- Consult the constitution: `.specify/memory/constitution.md`
