# Data Model: Task Management

**Feature**: Task Management REST API
**Branch**: `001-task-api`
**Date**: 2026-03-01

---

## Entities

### Task

Represents a personal task item owned by a single user.

**Fields**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | Primary Key, Auto-generated | Unique task identifier |
| user_id | UUID | Foreign Key (User), Not Null | Owning user's identifier |
| title | String | Not Null, Min 1 char, Max 200 chars | Task title (required) |
| description | String | Optional, Max 2000 chars | Detailed task description |
| completed | Boolean | Default: false | Completion status |
| created_at | DateTime | Auto-generated (UTC) | Task creation timestamp |
| updated_at | DateTime | Auto-updated (UTC) | Last modification timestamp |

**Relationships**:
- Task → User: Many-to-One (multiple tasks belong to one user)
- User → Task: One-to-Many (one user can have multiple tasks)

**Validation Rules**:
1. Title MUST be non-empty and non-whitespace
2. Title MUST NOT exceed 200 characters
3. Description MUST NOT exceed 2000 characters (if provided)
4. User_id MUST be a valid UUID
5. Completed defaults to false on creation

**State Transitions**:
```
[Created] ──toggle──> [Completed]
    ↑                       ↓
    └──────toggle───────────┘
```

---

## SQLModel Definition

```python
from datetime import datetime
from decimal import UUID
from sqlmodel import Field, SQLModel, Relationship
from typing import Optional

class TaskBase(SQLModel):
    """Base Task schema with shared fields"""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    completed: bool = Field(default=False)

class Task(TaskBase, table=True):
    """Database Task model"""
    __tablename__ = "tasks"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", nullable=False, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"onupdate": datetime.utcnow})

class TaskCreate(TaskBase):
    """Schema for task creation input"""
    pass

class TaskUpdate(SQLModel):
    """Schema for task update input"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    completed: Optional[bool] = None

class TaskResponse(TaskBase):
    """Schema for task response"""
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime
```

---

## Database Schema

### Tasks Table

```sql
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    description VARCHAR(2000),
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_user_completed ON tasks(user_id, completed);
```

---

## User Entity (Reference Only)

**Note**: User entity is managed by the Authentication & Security Layer, not this API.

**Fields** (for reference):

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Unique user identifier |
| email | String | User's email (unique) |

**Integration**:
- Backend receives user_id from JWT token claims
- User validation occurs in authentication layer
- Backend enforces user_id matching from token

---

## Entity Relationship Diagram

```
┌─────────────┐         ┌──────────────┐
│    User     │         │     Task     │
├─────────────┤         ├──────────────┤
│ id (PK)     │◄────────┤ user_id (FK) │
│ email       │   1:N   │ id (PK)      │
│             │         │ title        │
│             │         │ description  │
│             │         │ completed    │
│             │         │ created_at   │
│             │         │ updated_at   │
└─────────────┘         └──────────────┘
```

---

## Migration Strategy

**Initial Migration**: Create tasks table with indexes

**Alembic Migration File**:
```python
"""create tasks table

Revision ID: initial
Revises: 
Create Date: 2026-03-01

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

def upgrade():
    op.create_table(
        'tasks',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.String(length=2000), nullable=True),
        sa.Column('completed', sa.Boolean(), nullable=False, default=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, default=sa.func.now(), onupdate=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    op.create_index('idx_tasks_user_id', 'tasks', ['user_id'])
    op.create_index('idx_tasks_user_completed', 'tasks', ['user_id', 'completed'])

def downgrade():
    op.drop_index('idx_tasks_user_completed', table_name='tasks')
    op.drop_index('idx_tasks_user_id', table_name='tasks')
    op.drop_table('tasks')
```
