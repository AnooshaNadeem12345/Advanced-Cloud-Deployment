# Research: Task Management REST API

**Feature**: Task Management REST API
**Branch**: `001-task-api`
**Date**: 2026-03-01
**Purpose**: Resolve all technical unknowns and document best practices for implementation

---

## Technology Decisions

### Decision: FastAPI for API Framework

**Rationale**: 
- Native async support aligns with constitution's structured error handling requirement
- Automatic OpenAPI schema generation
- Pydantic integration for request/response validation
- Dependency injection system ideal for JWT verification
- Best-in-class performance for Python REST APIs

**Alternatives Considered**:
- Flask: Simpler but lacks async support and automatic validation
- Django REST Framework: Heavier, includes unnecessary ORM and auth systems
- Starlette: Lower-level; FastAPI provides better developer experience

---

## Best Practices

### FastAPI Project Structure

**Pattern**: Layered architecture (Routes → Services → Repositories)

```
backend/
├── src/
│   ├── api/          # Routes (HTTP layer only)
│   ├── services/     # Business logic
│   ├── repositories/ # Data access
│   ├── models/       # Database entities
│   ├── schemas/      # Pydantic models
│   └── core/         # Configuration, security
```

**Key Rules**:
- Routes call services only (never repositories directly)
- Services enforce business rules and ownership
- Repositories handle DB queries with mandatory user_id filtering
- No circular dependencies between layers

---

### SQLModel + Neon Serverless PostgreSQL

**Connection Pattern**:
```python
from sqlmodel import SQLModel, create_engine
from neon import neon_db_url

engine = create_engine(
    neon_db_url,
    pool_pre_ping=True,  # Handle serverless connection drops
    pool_size=10,
    max_overflow=20
)
```

**Best Practices**:
- Use `pool_pre_ping=True` for serverless DBs (handles connection recycling)
- Keep connection pool modest (serverless scales automatically)
- All queries must include `WHERE user_id = :user_id`
- Use SQLModel's `select()` with explicit column selection

---

### JWT Verification (Stateless)

**Flow**:
1. Extract `Authorization: Bearer <token>` header
2. Decode JWT using shared secret (`BETTER_AUTH_SECRET`)
3. Verify signature algorithm (HS256 or RS256)
4. Check `exp` claim (expiration)
5. Extract `sub` or `user_id` claim
6. Inject user_id into request context

**Constitution Requirements**:
- Max 7-day expiration enforced at token issuance
- No session storage (stateless verification only)
- 401 for invalid/missing tokens
- 403 for user_id mismatch

**Implementation Pattern**:
```python
from fastapi import Depends, HTTPException, status
from jose import jwt, JWTError

async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    try:
        payload = jwt.decode(token, SECRET, algorithms=["HS256"])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return {"user_id": user_id}
    except JWTError:
        raise HTTPException(status_code=401, detail="Token verification failed")
```

---

### Standardized Error Response Format

**Constitution Requirement**: All responses follow:
```json
{
  "success": boolean,
  "data": object | null,
  "error": string | null
}
```

**Implementation Pattern**:
```python
from pydantic import BaseModel
from typing import Optional, Generic, TypeVar

T = TypeVar("T")

class APIResponse(BaseModel, Generic[T]):
    success: bool
    data: Optional[T] = None
    error: Optional[str] = None

# Success response
return APIResponse(success=True, data=task)

# Error response
raise HTTPException(
    status_code=404,
    detail=APIResponse(success=False, error="Task not found").model_dump_json()
)
```

---

### User Ownership Enforcement

**Service Layer Pattern**:
```python
async def get_task_for_user(
    task_id: UUID,
    user_id: UUID,
    db: AsyncSession
) -> Task:
    task = await task_repository.get_by_id(db, task_id)
    if not task or task.user_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
```

**Repository Layer Pattern**:
```python
async def get_by_user_id(
    db: AsyncSession,
    user_id: UUID
) -> List[Task]:
    result = await db.exec(
        select(Task).where(Task.user_id == user_id)
    )
    return result.all()
```

**Key Rule**: Every repository query MUST filter by user_id. No exceptions.

---

### Testing Strategy

**Test Pyramid**:
```
        /\
       /  \      Contract Tests (API surface)
      /----\
     /      \    Integration Tests (routes + services)
    /--------\
   /          \  Unit Tests (services, repositories)
  /------------\
```

**Unit Tests** (70%):
- Service logic without HTTP overhead
- Repository queries with mocked DB
- JWT verification edge cases

**Integration Tests** (20%):
- Full request/response cycle
- Database interactions
- Authentication flow

**Contract Tests** (10%):
- OpenAPI schema compliance
- Response format validation
- Error code correctness

---

## Security Considerations

### JWT Security

1. **Token Storage**: Client responsibility (not stored server-side)
2. **Signature Verification**: Always verify with shared secret
3. **Expiration**: Enforce max 7 days per constitution
4. **Algorithm**: Use HS256 minimum; prefer RS256 for production
5. **Claims**: Validate `sub`, `exp`, `iat` at minimum

### SQL Injection Prevention

- SQLModel parameterizes all queries automatically
- Never use raw SQL except in Alembic migrations
- Validate all user input with Pydantic schemas

### Rate Limiting (Future)

- Consider adding rate limiting per user_id
- Use token bucket or sliding window algorithm
- Return 429 Too Many Requests when exceeded

---

## Performance Optimization

### Database Query Optimization

1. **Indexing**:
   - `CREATE INDEX idx_tasks_user_id ON tasks(user_id)`
   - Composite index: `CREATE INDEX idx_tasks_user_completed ON tasks(user_id, completed)`

2. **Connection Pooling**:
   - Pool size: 10-20 connections
   - Enable `pool_pre_ping` for serverless
   - Monitor connection churn

3. **Query Patterns**:
   - Use `select()` with explicit columns
   - Avoid `SELECT *` in production code
   - Batch operations when possible

---

## Compliance Checklist

| Requirement | Implementation | Verified |
|-------------|---------------|----------|
| Python 3.12 | Target version in pyproject.toml | ⬜ |
| FastAPI | All endpoints use FastAPI | ⬜ |
| SQLModel | ORM for all DB operations | ⬜ |
| Neon PostgreSQL | Connection string via env var | ⬜ |
| Alembic | Migration framework configured | ⬜ |
| No raw SQL | Only in migration files | ⬜ |
| JWT verification | Stateless, max 7 days | ⬜ |
| User ownership | Enforced at service layer | ⬜ |
| Standardized errors | JSON format with success/data/error | ⬜ |
| Layered structure | Routes → Services → Repositories | ⬜ |

---

## Next Steps

1. Generate data model (data-model.md)
2. Create OpenAPI contracts (contracts/openapi.yaml)
3. Write quickstart guide (quickstart.md)
4. Update agent context with technology additions
