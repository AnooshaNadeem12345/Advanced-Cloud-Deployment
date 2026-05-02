# Data Model: Integration & Deployment

**Feature**: 001-integration-deployment  
**Date**: 2026-04-02  
**Purpose**: Document database schema design for Neon PostgreSQL integration

---

## Overview

Single Neon PostgreSQL database with two logically separated schemas:
- **`auth` schema**: Managed by Better Auth (users, sessions, accounts)
- **`tasks` schema**: Managed by Task API (tasks, user references)

Both schemas share the same connection string but query different schemas via URL parameter.

---

## Database Connection Strategy

### Connection String Format

```
DATABASE_URL=postgresql://user:password@host.neon.tech/database_name?schema=<schema_name>
```

### Service-Specific Connections

**Next.js (Auth Schema)**:
```
DATABASE_URL=postgresql://user:pass@ep-xxx.us-east-2.aws.neon.tech/taskdb?schema=auth
```

**FastAPI (Tasks Schema)**:
```
DATABASE_URL=postgresql://user:pass@ep-xxx.us-east-2.aws.neon.tech/taskdb?schema=tasks
```

### Connection Pooling

Neon Serverless Driver handles connection pooling automatically:
- No need for PgBouncer or external pooler
- Connections scale to zero when idle
- Cold starts typically < 500ms

---

## Auth Schema (Better Auth)

### Table: `auth.users`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Unique user identifier |
| `email` | TEXT | UNIQUE, NOT NULL | User's email address |
| `email_verified` | BOOLEAN | DEFAULT false | Email verification status |
| `name` | TEXT | NULL | User's display name |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Account creation timestamp |
| `updated_at` | TIMESTAMP | DEFAULT NOW() | Last profile update |

**Indexes**:
- `idx_users_email` ON `auth.users(email)`

---

### Table: `auth.sessions`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Session identifier |
| `user_id` | UUID | FOREIGN KEY → auth.users(id), NOT NULL | Reference to user |
| `token` | TEXT | UNIQUE, NOT NULL | Session token (JWT) |
| `expires_at` | TIMESTAMP | NOT NULL | Session expiration |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Session creation |

**Indexes**:
- `idx_sessions_user_id` ON `auth.sessions(user_id)`
- `idx_sessions_token` ON `auth.sessions(token)`
- `idx_sessions_expires_at` ON `auth.sessions(expires_at)`

---

### Table: `auth.accounts`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Account identifier |
| `user_id` | UUID | FOREIGN KEY → auth.users(id), NOT NULL | Reference to user |
| `provider_id` | TEXT | NOT NULL | Auth provider (e.g., "credential") |
| `account_id` | TEXT | NOT NULL | Provider account ID |
| `password_hash` | TEXT | NULL | Hashed password (for credential provider) |

**Indexes**:
- `idx_accounts_user_id` ON `auth.accounts(user_id)`
- `idx_accounts_provider` ON `auth.accounts(provider_id, account_id)`

---

### Table: `auth.verification_tokens`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Token identifier |
| `token` | TEXT | UNIQUE, NOT NULL | Verification token |
| `identifier` | TEXT | NOT NULL | What it verifies (email, etc.) |
| `expires_at` | TIMESTAMP | NOT NULL | Token expiration |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Token creation |

**Indexes**:
- `idx_verification_token` ON `auth.verification_tokens(token)`

---

## Tasks Schema (Task API)

### Table: `tasks.users` (Read-Only Reference)

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, FOREIGN KEY → auth.users(id) | User identifier (mirrored from auth) |
| `email` | TEXT | NOT NULL | User's email (denormalized for queries) |

**Note**: This table is populated via triggers or application logic when users sign up. It allows task queries without cross-schema joins.

**Indexes**:
- `idx_tasks_users_id` ON `tasks.users(id)`

---

### Table: `tasks.tasks`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Task identifier |
| `user_id` | UUID | FOREIGN KEY → tasks.users(id), NOT NULL | Task owner |
| `title` | TEXT | NOT NULL | Task title (required) |
| `description` | TEXT | NULL | Task description (optional) |
| `completed` | BOOLEAN | DEFAULT false | Completion status |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Task creation |
| `updated_at` | TIMESTAMP | DEFAULT NOW() | Last update |

**Indexes**:
- `idx_tasks_user_id` ON `tasks.tasks(user_id)`
- `idx_tasks_completed` ON `tasks.tasks(completed)`
- `idx_tasks_created_at` ON `tasks.tasks(created_at)`

**Validation Rules**:
- `title` cannot be empty or whitespace-only (enforced at application layer)
- `user_id` must match authenticated user (enforced at service layer)

---

## Schema Migration Strategy

### Better Auth Migrations (Auth Schema)

Better Auth automatically creates and migrates auth schema tables on first run:

```typescript
// Next.js: lib/db.ts
import { betterAuth } from 'better-auth';
import { neon } from '@neondatabase/serverless';

const sql = neon(process.env.DATABASE_URL!);

export const auth = betterAuth({
  database: {
    provider: 'postgresql',
    type: 'neon',
    url: process.env.DATABASE_URL!,
  },
  // ... other config
});
```

**First Run**: Better Auth creates all auth schema tables automatically.

---

### Task API Migrations (Tasks Schema)

Alembic manages tasks schema migrations:

**Migration File Example** (`backend/migrations/versions/001_create_tasks.py`):

```python
"""create tasks schema and tasks table

Revision ID: 001
Revises: 
Create Date: 2026-04-02

"""
from alembic import op
import sqlalchemy as sa

revision = '001'
down_revision = None
branch_labels = None

def upgrade():
    # Create tasks schema if not exists
    op.execute('CREATE SCHEMA IF NOT EXISTS tasks')
    
    # Create users reference table
    op.create_table(
        'users',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('email', sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        schema='tasks'
    )
    
    # Create tasks table
    op.create_table(
        'tasks',
        sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('title', sa.Text(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('completed', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('NOW()'), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['tasks.users.id'], ondelete='CASCADE'),
        schema='tasks'
    )
    
    # Create indexes
    op.create_index('idx_tasks_user_id', 'tasks.tasks', ['user_id'], schema='tasks')
    op.create_index('idx_tasks_completed', 'tasks.tasks', ['completed'], schema='tasks')

def downgrade():
    op.drop_table('tasks', schema='tasks')
    op.drop_table('users', schema='tasks')
    op.execute('DROP SCHEMA IF EXISTS tasks')
```

**Run Migration**:
```bash
cd backend
alembic upgrade head
```

---

## Data Flow Diagram

```
┌─────────────────┐
│   User Signup   │
│  (Next.js App)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Better Auth    │
│ (Next.js API)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ auth.users      │
│ auth.sessions   │
│ auth.accounts   │
└────────┬────────┘
         │
         │ (User created)
         │
         ▼
┌─────────────────┐
│ tasks.users     │
│ (sync via app)  │
└────────┬────────┘
         │
         │ (User owns tasks)
         │
         ▼
┌─────────────────┐
│ tasks.tasks     │
│ (FastAPI CRUD)  │
└─────────────────┘
```

---

## Security Considerations

### User Isolation

All task queries must include `WHERE user_id = :authenticated_user_id`:

```python
# FastAPI service layer
async def get_user_tasks(user_id: UUID, db: AsyncSession):
    result = await db.execute(
        select(Task).where(Task.user_id == user_id)
    )
    return result.scalars().all()
```

### Cross-Schema Joins (Avoided)

Do NOT join across schemas:
```sql
-- AVOID: Cross-schema join
SELECT t.*, u.email
FROM tasks.tasks t
JOIN auth.users u ON t.user_id = u.id;
```

Instead, use denormalized `tasks.users` table for user data in task queries.

### Connection String Security

- Never commit DATABASE_URL to version control
- Use environment variables exclusively
- Rotate credentials if compromised
- Use Neon's IP allowlist for production (optional)

---

## Entity Reference

### User

- **Source**: `auth.users` (authoritative)
- **Referenced By**: `tasks.tasks.user_id`
- **Lifecycle**: Created on signup, persists indefinitely
- **Attributes**: id, email, email_verified, name, created_at, updated_at

### Task

- **Source**: `tasks.tasks`
- **Owner**: `tasks.users.id` (mirrored from `auth.users.id`)
- **Lifecycle**: Created by user, deleted by user or account deletion
- **Attributes**: id, user_id, title, description, completed, created_at, updated_at
- **Validation**: title non-empty, user_id matches authenticated user

### Session

- **Source**: `auth.sessions`
- **Owner**: `auth.users.id`
- **Lifecycle**: Created on login, expires after 7 days or logout
- **Attributes**: id, user_id, token, expires_at, created_at

---

## Testing Strategy

### Schema Verification

```sql
-- Verify auth schema tables
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'auth';

-- Verify tasks schema tables
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'tasks';
```

### Connection Test

```bash
# Test auth schema connection
psql "$DATABASE_URL?schema=auth" -c "SELECT COUNT(*) FROM auth.users;"

# Test tasks schema connection
psql "$DATABASE_URL?schema=tasks" -c "SELECT COUNT(*) FROM tasks.tasks;"
```

---

## Migration Checklist

- [ ] Neon database provisioned
- [ ] DATABASE_URL obtained (with schema parameter)
- [ ] Better Auth migration run (auth schema)
- [ ] Alembic migration run (tasks schema)
- [ ] Indexes verified on all foreign keys
- [ ] Connection test successful for both schemas
- [ ] Schema isolation verified (no cross-schema queries)
