# Integration API Contracts

**Feature**: 001-integration-deployment  
**Date**: 2026-04-02  
**Purpose**: Document API contracts for service integration (CORS, health checks, authentication)

---

## Overview

This document defines the integration points between services:
- **Frontend (Next.js)** → **Backend (FastAPI)**: Task CRUD operations
- **Frontend (Next.js)** → **Auth (Better Auth)**: Authentication flows
- **Health Checks**: Service status verification

All communication is via REST APIs with JSON payloads and JWT authentication.

---

## Service Endpoints

### Frontend (Next.js)

**Base URL**: 
- Local: `http://localhost:3000`
- Production: `https://<your-app>.vercel.app`

**Auth Endpoints** (Better Auth integrated in Next.js):

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/sign-up` | Create new account | ❌ |
| POST | `/api/auth/sign-in` | Login with credentials | ❌ |
| POST | `/api/auth/sign-out` | Logout current session | ✅ |
| GET | `/api/auth/session` | Get current session | ✅ |

---

### Backend (FastAPI)

**Base URL**:
- Local: `http://localhost:8000`
- Production: `https://<your-app>.railway.app` or `https://<your-app>.onrender.com`

**Task Endpoints**:

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/{user_id}/tasks` | List all user tasks | ✅ |
| POST | `/api/{user_id}/tasks` | Create new task | ✅ |
| GET | `/api/{user_id}/tasks/{task_id}` | Get task details | ✅ |
| PATCH | `/api/{user_id}/tasks/{task_id}` | Update task | ✅ |
| DELETE | `/api/{user_id}/tasks/{task_id}` | Delete task | ✅ |
| PATCH | `/api/{user_id}/tasks/{task_id}/complete` | Toggle completion | ✅ |

**Health Check**:

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/health` | Service health status | ❌ |

---

## Request/Response Contracts

### Health Check

**Request**:
```http
GET /health HTTP/1.1
Host: localhost:8000
```

**Response (200 OK)**:
```json
{
  "status": "healthy",
  "service": "task-api",
  "timestamp": "2026-04-02T12:00:00Z"
}
```

---

### Authentication Contracts

#### Sign Up

**Request**:
```http
POST /api/auth/sign-up HTTP/1.1
Host: localhost:3000
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePassword123!"
}
```

**Response (200 OK)**:
```json
{
  "user": {
    "id": "uuid-string",
    "email": "user@example.com",
    "name": null
  },
  "session": {
    "token": "jwt-token-string",
    "expires_at": "2026-04-09T12:00:00Z"
  }
}
```

**Response (400 Bad Request)**:
```json
{
  "error": {
    "code": "INVALID_CREDENTIALS",
    "message": "Email already exists"
  }
}
```

---

#### Sign In

**Request**:
```http
POST /api/auth/sign-in HTTP/1.1
Host: localhost:3000
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePassword123!"
}
```

**Response (200 OK)**:
```json
{
  "user": {
    "id": "uuid-string",
    "email": "user@example.com",
    "name": null
  },
  "session": {
    "token": "jwt-token-string",
    "expires_at": "2026-04-09T12:00:00Z"
  }
}
```

**Response (401 Unauthorized)**:
```json
{
  "error": {
    "code": "INVALID_CREDENTIALS",
    "message": "Invalid email or password"
  }
}
```

---

### Task Management Contracts

#### List Tasks

**Request**:
```http
GET /api/{user_id}/tasks HTTP/1.1
Host: localhost:8000
Authorization: Bearer <jwt-token>
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": [
    {
      "id": "task-uuid",
      "user_id": "user-uuid",
      "title": "Complete project",
      "description": "Finish the integration spec",
      "completed": false,
      "created_at": "2026-04-02T10:00:00Z",
      "updated_at": "2026-04-02T10:00:00Z"
    }
  ]
}
```

**Response (401 Unauthorized)**:
```json
{
  "success": false,
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Missing or invalid authentication token"
  }
}
```

**Response (403 Forbidden)**:
```json
{
  "success": false,
  "error": {
    "code": "FORBIDDEN",
    "message": "User ID mismatch: token user does not match request user"
  }
}
```

---

#### Create Task

**Request**:
```http
POST /api/{user_id}/tasks HTTP/1.1
Host: localhost:8000
Authorization: Bearer <jwt-token>
Content-Type: application/json

{
  "title": "Complete project",
  "description": "Finish the integration spec"
}
```

**Response (201 Created)**:
```json
{
  "success": true,
  "data": {
    "id": "task-uuid",
    "user_id": "user-uuid",
    "title": "Complete project",
    "description": "Finish the integration spec",
    "completed": false,
    "created_at": "2026-04-02T12:00:00Z",
    "updated_at": "2026-04-02T12:00:00Z"
  }
}
```

**Response (400 Bad Request)**:
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Title cannot be empty"
  }
}
```

---

#### Update Task

**Request**:
```http
PATCH /api/{user_id}/tasks/{task_id} HTTP/1.1
Host: localhost:8000
Authorization: Bearer <jwt-token>
Content-Type: application/json

{
  "title": "Updated project title",
  "description": "Updated description"
}
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": {
    "id": "task-uuid",
    "user_id": "user-uuid",
    "title": "Updated project title",
    "description": "Updated description",
    "completed": false,
    "created_at": "2026-04-02T10:00:00Z",
    "updated_at": "2026-04-02T12:30:00Z"
  }
}
```

**Response (404 Not Found)**:
```json
{
  "success": false,
  "error": {
    "code": "NOT_FOUND",
    "message": "Task not found"
  }
}
```

---

#### Toggle Task Completion

**Request**:
```http
PATCH /api/{user_id}/tasks/{task_id}/complete HTTP/1.1
Host: localhost:8000
Authorization: Bearer <jwt-token>
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": {
    "id": "task-uuid",
    "user_id": "user-uuid",
    "title": "Complete project",
    "description": "Finish the integration spec",
    "completed": true,
    "created_at": "2026-04-02T10:00:00Z",
    "updated_at": "2026-04-02T12:45:00Z"
  }
}
```

---

#### Delete Task

**Request**:
```http
DELETE /api/{user_id}/tasks/{task_id} HTTP/1.1
Host: localhost:8000
Authorization: Bearer <jwt-token>
```

**Response (204 No Content)**:
```
(no body)
```

---

## CORS Configuration

### FastAPI CORS Middleware

**Configuration** (backend/src/main.py):

```python
from fastapi.middleware.cors import CORSMiddleware
import os

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Local development
        os.getenv("FRONTEND_URL", "https://localhost:3000"),  # Production
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
```

### CORS Headers

**Preflight Request**:
```http
OPTIONS /api/user-uuid/tasks HTTP/1.1
Host: localhost:8000
Origin: http://localhost:3000
Access-Control-Request-Method: POST
Access-Control-Request-Headers: Authorization, Content-Type

```

**Preflight Response**:
```http
HTTP/1.1 200 OK
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Allow-Credentials: true
Access-Control-Allow-Methods: GET, POST, PATCH, DELETE, OPTIONS
Access-Control-Allow-Headers: Authorization, Content-Type
```

### CORS Validation Checklist

- [ ] `allow_origins` includes frontend URL (no wildcards with credentials)
- [ ] `allow_credentials=True` set for JWT token support
- [ ] `Authorization` header in `allow_headers`
- [ ] `Content-Type` header in `allow_headers`
- [ ] All HTTP methods (GET, POST, PATCH, DELETE, OPTIONS) allowed

---

## Authentication Flow

### JWT Token Structure

**Header**:
```json
{
  "alg": "HS256",
  "typ": "JWT"
}
```

**Payload**:
```json
{
  "sub": "user-uuid",
  "email": "user@example.com",
  "exp": 1712000000,
  "iat": 1711395200
}
```

**Signature**:
```
HMACSHA256(base64UrlEncode(header) + "." + base64UrlEncode(payload), BETTER_AUTH_SECRET)
```

### Token Verification (FastAPI)

**Dependency**:
```python
from fastapi import Depends, HTTPException, status
from jose import jwt, JWTError

async def get_current_user(
    authorization: str = Header(...),
) -> dict:
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid authentication scheme")
        
        payload = jwt.decode(
            token,
            os.getenv("BETTER_AUTH_SECRET"),
            algorithms=["HS256"]
        )
        
        return {
            "user_id": payload["sub"],
            "email": payload["email"]
        }
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
```

### Authorization Header Format

```
Authorization: Bearer <jwt-token>
```

**Example**:
```http
GET /api/user-uuid/tasks HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## Error Taxonomy

### Client Errors (4xx)

| Code | Meaning | When Returned |
|------|---------|---------------|
| 400 | Bad Request | Validation errors, empty title, malformed JSON |
| 401 | Unauthorized | Missing token, invalid token, expired token |
| 403 | Forbidden | User ID mismatch, attempting to access another user's resource |
| 404 | Not Found | Task does not exist, endpoint does not exist |

### Server Errors (5xx)

| Code | Meaning | When Returned |
|------|---------|---------------|
| 500 | Internal Server Error | Database connection failure, unexpected exception |
| 503 | Service Unavailable | Database unavailable, service starting up |

### Error Response Format

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable description",
    "details": {}  // Optional, validation errors only
  }
}
```

---

## Integration Testing

### Smoke Test Sequence

**1. Health Check**:
```bash
curl http://localhost:8000/health
# Expected: {"status": "healthy", ...}
```

**2. Sign Up**:
```bash
curl -X POST http://localhost:3000/api/auth/sign-up \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "Test123!"}'
# Expected: 200 OK with user + session
```

**3. Create Task**:
```bash
curl -X POST http://localhost:8000/api/user-uuid/tasks \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{"title": "Test task"}'
# Expected: 201 Created with task data
```

**4. List Tasks**:
```bash
curl http://localhost:8000/api/user-uuid/tasks \
  -H "Authorization: Bearer <token>"
# Expected: 200 OK with task list
```

**5. Toggle Completion**:
```bash
curl -X PATCH http://localhost:8000/api/user-uuid/tasks/task-uuid/complete \
  -H "Authorization: Bearer <token>"
# Expected: 200 OK with updated task
```

**6. Delete Task**:
```bash
curl -X DELETE http://localhost:8000/api/user-uuid/tasks/task-uuid \
  -H "Authorization: Bearer <token>"
# Expected: 204 No Content
```

---

## Environment Variable Reference

### Next.js (Frontend)

| Variable | Purpose | Example |
|----------|---------|---------|
| `BETTER_AUTH_SECRET` | JWT signing secret (shared with backend) | `a1b2c3d4...` |
| `BETTER_AUTH_URL` | Base URL for auth callbacks | `http://localhost:3000` |
| `DATABASE_URL` | Neon connection (auth schema) | `postgresql://...?schema=auth` |
| `NEXT_PUBLIC_API_URL` | Backend API base URL | `http://localhost:8000` |

### FastAPI (Backend)

| Variable | Purpose | Example |
|----------|---------|---------|
| `BETTER_AUTH_SECRET` | JWT verification secret (shared) | `a1b2c3d4...` |
| `DATABASE_URL` | Neon connection (tasks schema) | `postgresql://...?schema=tasks` |
| `FRONTEND_URL` | CORS allowed origin | `http://localhost:3000` |

---

## Contract Validation Checklist

- [ ] All endpoints documented with request/response examples
- [ ] Error responses follow standard format
- [ ] JWT authentication flow documented
- [ ] CORS configuration specified
- [ ] Environment variables mapped
- [ ] Smoke test sequence defined
- [ ] User isolation enforced (403 on mismatch)
- [ ] Health check endpoint available

**Ready for Deployment**: ✅
