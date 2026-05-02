# Data Model: Advanced Task Management Features

**Feature**: 005-advanced-task-features  
**Date**: 2026-05-01  
**Status**: Complete

## Overview

This document defines the database schema extensions and entity relationships for advanced task management features. All entities maintain user isolation through `user_id` foreign keys and follow the existing SQLModel patterns established in Spec 001.

## Entity Relationship Diagram

```
┌─────────────────┐
│     User        │ (existing, from Spec 002)
│─────────────────│
│ id (UUID) PK    │
└─────────────────┘
         │
         │ 1:N
         ▼
┌─────────────────────────────────┐
│          Task (Extended)        │
│─────────────────────────────────│
│ id (UUID) PK                    │
│ user_id (UUID) FK → User        │
│ title (String)                  │
│ description (String, nullable)  │
│ completed (Boolean)             │
│ due_date (DateTime, nullable)   │◄─────┐
│ priority (Enum, nullable)       │      │
│ recurrence_parent_id (UUID, FK) │──┐   │
│ created_at (DateTime)           │  │   │
│ updated_at (DateTime)           │  │   │
│ version (Integer)               │  │   │ 1:N
│ search_vector (TSVector)        │  │   │
└─────────────────────────────────┘  │   │
         │                            │   │
         │ N:M                        │   │
         ▼                            │   │
┌─────────────────┐                  │   │
│    TaskTag      │                  │   │
│─────────────────│                  │   │
│ task_id (UUID)  │                  │   │
│ tag_id (UUID)   │                  │   │
└─────────────────┘                  │   │
         │                            │   │
         │ N:1                        │   │
         ▼                            │   │
┌─────────────────────────┐          │   │
│         Tag             │          │   │
│─────────────────────────│          │   │
│ id (UUID) PK            │          │   │
│ user_id (UUID) FK       │          │   │
│ name (String)           │          │   │
│ color (String)          │          │   │
│ created_at (DateTime)   │          │   │
└─────────────────────────┘          │   │
                                     │   │
┌─────────────────────────────────┐  │   │
│         Reminder                │  │   │
│─────────────────────────────────│  │   │
│ id (UUID) PK                    │  │   │
│ task_id (UUID) FK → Task        │──┘   │
│ user_id (UUID) FK → User        │      │
│ reminder_time (DateTime)        │      │
│ reminder_offset (String, null)  │      │
│ channels (JSON Array)           │      │
│ status (Enum)                   │      │
│ snoozed_until (DateTime, null)  │      │
│ created_at (DateTime)           │      │
└─────────────────────────────────┘      │
                                         │
┌─────────────────────────────────┐      │
│     RecurringPattern            │      │
│─────────────────────────────────│      │
│ id (UUID) PK                    │      │
│ task_id (UUID) FK → Task        │──────┘
│ user_id (UUID) FK → User        │
│ frequency (Enum)                │
│ interval (Integer)              │
│ by_weekday (JSON Array, null)   │
│ by_monthday (Integer, null)     │
│ by_month (Integer, null)        │
│ start_date (DateTime)           │
│ end_date (DateTime, null)       │
│ rrule_string (String)           │
│ created_at (DateTime)           │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│       SavedFilter               │
│─────────────────────────────────│
│ id (UUID) PK                    │
│ user_id (UUID) FK → User        │
│ name (String)                   │
│ filter_criteria (JSON)          │
│ is_default (Boolean)            │
│ created_at (DateTime)           │
│ updated_at (DateTime)           │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│        TaskEvent                │
│─────────────────────────────────│
│ id (UUID) PK                    │
│ event_type (Enum)               │
│ task_id (UUID) FK → Task        │
│ user_id (UUID) FK → User        │
│ event_data (JSON)               │
│ timestamp (DateTime)            │
└─────────────────────────────────┘
```

## Entity Definitions

### 1. Task (Extended)

**Purpose**: Extends existing task entity with due dates, priorities, and recurrence support.

**SQLModel Definition**:
```python
from datetime import datetime
from typing import Optional
from uuid import UUID
from enum import Enum
from sqlmodel import Field, SQLModel, Column
from sqlalchemy.dialects.postgresql import TSVECTOR

class PriorityLevel(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NONE = "none"

class Task(SQLModel, table=True):
    __tablename__ = "tasks"
    
    # Existing fields
    id: UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: UUID = Field(..., nullable=False, index=True)
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # New fields for advanced features
    due_date: Optional[datetime] = Field(
        None,
        description="Task deadline (UTC timezone)",
        index=True  # Index for filtering by due date
    )
    priority: Optional[PriorityLevel] = Field(
        None,
        description="Task priority level",
        index=True  # Index for filtering by priority
    )
    recurrence_parent_id: Optional[UUID] = Field(
        None,
        foreign_key="tasks.id",
        description="Parent task ID if this is a recurring instance"
    )
    version: int = Field(
        default=1,
        description="Version number for optimistic locking"
    )
    search_vector: Optional[str] = Field(
        None,
        sa_column=Column(TSVECTOR),
        description="Full-text search vector (managed by trigger)"
    )
    
    # Composite indexes for common queries
    __table_args__ = (
        Index("ix_tasks_user_due_date", "user_id", "due_date"),
        Index("ix_tasks_user_priority", "user_id", "priority"),
        Index("ix_tasks_user_completed", "user_id", "completed"),
        Index("ix_tasks_search", "search_vector", postgresql_using="gin"),
    )
```

**Validation Rules**:
- `title`: Required, 1-200 characters
- `description`: Optional, max 2000 characters
- `due_date`: Must be in future or null (validated at service layer)
- `priority`: Must be one of: high, medium, low, none, or null
- `recurrence_parent_id`: Must reference existing task owned by same user
- `version`: Auto-incremented on each update

**State Transitions**:
- `completed`: false → true (mark complete), true → false (reopen)
- `priority`: any → any (can change freely)
- `due_date`: null → datetime (set deadline), datetime → datetime (reschedule), datetime → null (remove deadline)

---

### 2. Tag

**Purpose**: User-defined labels for categorizing tasks.

**SQLModel Definition**:
```python
class Tag(SQLModel, table=True):
    __tablename__ = "tags"
    
    id: UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: UUID = Field(..., nullable=False, index=True)
    name: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Tag name (unique per user)"
    )
    color: str = Field(
        default="#3B82F6",  # Default blue
        regex="^#[0-9A-Fa-f]{6}$",
        description="Hex color code for visual distinction"
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_user_tag_name"),
        Index("ix_tags_user_id", "user_id"),
    )
```

**Validation Rules**:
- `name`: Required, 1-50 characters, unique per user (case-insensitive)
- `color`: Must be valid hex color code (#RRGGBB)
- `user_id`: Required, must reference existing user

**Business Rules**:
- Tag names are case-insensitive for uniqueness ("Work" and "work" are the same)
- Deleting a tag removes it from all associated tasks
- Renaming a tag updates all task associations

---

### 3. TaskTag (Junction Table)

**Purpose**: Many-to-many relationship between tasks and tags.

**SQLModel Definition**:
```python
class TaskTag(SQLModel, table=True):
    __tablename__ = "task_tags"
    
    task_id: UUID = Field(
        ...,
        foreign_key="tasks.id",
        primary_key=True,
        ondelete="CASCADE"
    )
    tag_id: UUID = Field(
        ...,
        foreign_key="tags.id",
        primary_key=True,
        ondelete="CASCADE"
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    __table_args__ = (
        Index("ix_task_tags_task_id", "task_id"),
        Index("ix_task_tags_tag_id", "tag_id"),
    )
```

**Validation Rules**:
- `task_id`: Must reference existing task
- `tag_id`: Must reference existing tag
- Composite primary key prevents duplicate associations
- Both task and tag must belong to same user (enforced at service layer)

**Cascade Behavior**:
- Deleting a task removes all its tag associations
- Deleting a tag removes all its task associations

---

### 4. Reminder

**Purpose**: Notification configuration for task deadlines.

**SQLModel Definition**:
```python
class ReminderStatus(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    SNOOZED = "snoozed"
    CANCELLED = "cancelled"

class NotificationChannel(str, Enum):
    IN_APP = "in_app"
    EMAIL = "email"
    PUSH = "push"

class Reminder(SQLModel, table=True):
    __tablename__ = "reminders"
    
    id: UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    task_id: UUID = Field(
        ...,
        foreign_key="tasks.id",
        nullable=False,
        ondelete="CASCADE"
    )
    user_id: UUID = Field(..., nullable=False, index=True)
    reminder_time: datetime = Field(
        ...,
        description="Absolute time when reminder should fire (UTC)",
        index=True  # Index for querying due reminders
    )
    reminder_offset: Optional[str] = Field(
        None,
        description="Relative offset from due date (e.g., '-1 day', '-2 hours')"
    )
    channels: list[NotificationChannel] = Field(
        default_factory=lambda: [NotificationChannel.IN_APP],
        sa_column=Column(JSON),
        description="Delivery channels for this reminder"
    )
    status: ReminderStatus = Field(
        default=ReminderStatus.PENDING,
        description="Current reminder status"
    )
    snoozed_until: Optional[datetime] = Field(
        None,
        description="If snoozed, when to re-trigger"
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    __table_args__ = (
        Index("ix_reminders_user_id", "user_id"),
        Index("ix_reminders_task_id", "task_id"),
        Index("ix_reminders_time_status", "reminder_time", "status"),
    )
```

**Validation Rules**:
- `reminder_time`: Must be in future when created
- `reminder_offset`: Must be valid duration string (e.g., "-1 day", "-2 hours")
- `channels`: Must contain at least one valid channel
- `snoozed_until`: Must be after current time if set
- Task must have a due_date to create reminder

**Business Rules**:
- When task due_date changes, recalculate reminder_time for relative reminders
- When reminder fires, status changes from PENDING to SENT
- Snoozed reminders reset to PENDING when snoozed_until time passes
- Cancelled reminders are not delivered

---

### 5. RecurringPattern

**Purpose**: Defines recurrence rules for generating task instances.

**SQLModel Definition**:
```python
class RecurrenceFrequency(str, Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"

class RecurringPattern(SQLModel, table=True):
    __tablename__ = "recurring_patterns"
    
    id: UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    task_id: UUID = Field(
        ...,
        foreign_key="tasks.id",
        nullable=False,
        unique=True,  # One pattern per task
        ondelete="CASCADE"
    )
    user_id: UUID = Field(..., nullable=False, index=True)
    frequency: RecurrenceFrequency = Field(
        ...,
        description="Base frequency (daily, weekly, monthly, yearly)"
    )
    interval: int = Field(
        default=1,
        ge=1,
        le=365,
        description="Interval between occurrences (e.g., every 2 weeks)"
    )
    by_weekday: Optional[list[int]] = Field(
        None,
        sa_column=Column(JSON),
        description="Days of week (0=Monday, 6=Sunday) for weekly recurrence"
    )
    by_monthday: Optional[int] = Field(
        None,
        ge=1,
        le=31,
        description="Day of month for monthly recurrence"
    )
    by_month: Optional[int] = Field(
        None,
        ge=1,
        le=12,
        description="Month for yearly recurrence"
    )
    start_date: datetime = Field(
        ...,
        description="First occurrence date"
    )
    end_date: Optional[datetime] = Field(
        None,
        description="Last occurrence date (null = infinite)"
    )
    rrule_string: str = Field(
        ...,
        description="RFC 5545 RRULE string for complex patterns"
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    __table_args__ = (
        Index("ix_recurring_patterns_user_id", "user_id"),
        Index("ix_recurring_patterns_task_id", "task_id"),
    )
```

**Validation Rules**:
- `interval`: Must be between 1 and 365
- `by_weekday`: If set, must contain integers 0-6
- `by_monthday`: If set, must be between 1 and 31
- `by_month`: If set, must be between 1 and 12
- `end_date`: Must be after start_date if set
- `rrule_string`: Must be valid RFC 5545 RRULE format

**Business Rules**:
- Task with recurring pattern is the "parent" task
- Generated instances have `recurrence_parent_id` pointing to parent
- Modifying parent pattern affects future instances only
- Deleting parent task deletes all future instances (past instances remain)
- Completing an instance doesn't affect other instances

---

### 6. SavedFilter

**Purpose**: User-defined filter combinations for quick access.

**SQLModel Definition**:
```python
class SavedFilter(SQLModel, table=True):
    __tablename__ = "saved_filters"
    
    id: UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: UUID = Field(..., nullable=False, index=True)
    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Display name for saved filter"
    )
    filter_criteria: dict = Field(
        ...,
        sa_column=Column(JSON),
        description="Filter parameters (priority, tags, due_date_range, etc.)"
    )
    is_default: bool = Field(
        default=False,
        description="Whether this is the user's default view"
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    __table_args__ = (
        Index("ix_saved_filters_user_id", "user_id"),
        UniqueConstraint("user_id", "name", name="uq_user_filter_name"),
    )
```

**Validation Rules**:
- `name`: Required, 1-100 characters, unique per user
- `filter_criteria`: Must be valid JSON object
- Only one filter per user can have `is_default=true`

**Filter Criteria Schema**:
```json
{
  "priority": ["high", "medium"],
  "tags": ["work", "urgent"],
  "completed": false,
  "due_date_range": {
    "start": "2026-05-01T00:00:00Z",
    "end": "2026-05-31T23:59:59Z"
  },
  "search_query": "budget report",
  "sort_by": "due_date",
  "sort_order": "asc"
}
```

---

### 7. TaskEvent

**Purpose**: Audit log for task lifecycle events.

**SQLModel Definition**:
```python
class TaskEventType(str, Enum):
    CREATED = "created"
    UPDATED = "updated"
    COMPLETED = "completed"
    REOPENED = "reopened"
    DELETED = "deleted"
    DUE_DATE_SET = "due_date_set"
    DUE_DATE_CHANGED = "due_date_changed"
    PRIORITY_CHANGED = "priority_changed"
    TAG_ADDED = "tag_added"
    TAG_REMOVED = "tag_removed"
    REMINDER_SENT = "reminder_sent"
    RECURRING_INSTANCE_GENERATED = "recurring_instance_generated"

class TaskEvent(SQLModel, table=True):
    __tablename__ = "task_events"
    
    id: UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    event_type: TaskEventType = Field(..., description="Type of event")
    task_id: UUID = Field(
        ...,
        foreign_key="tasks.id",
        nullable=False,
        ondelete="CASCADE"
    )
    user_id: UUID = Field(..., nullable=False, index=True)
    event_data: dict = Field(
        default_factory=dict,
        sa_column=Column(JSON),
        description="Event-specific payload"
    )
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        index=True
    )
    
    __table_args__ = (
        Index("ix_task_events_user_id", "user_id"),
        Index("ix_task_events_task_id", "task_id"),
        Index("ix_task_events_timestamp", "timestamp"),
        Index("ix_task_events_type", "event_type"),
    )
```

**Validation Rules**:
- `event_type`: Must be valid TaskEventType
- `event_data`: Must be valid JSON object
- Events are immutable (no updates or deletes)

**Event Data Examples**:
```json
// CREATED event
{
  "title": "Review budget report",
  "priority": "high",
  "due_date": "2026-05-15T15:00:00Z"
}

// DUE_DATE_CHANGED event
{
  "old_due_date": "2026-05-15T15:00:00Z",
  "new_due_date": "2026-05-20T15:00:00Z"
}

// TAG_ADDED event
{
  "tag_id": "uuid-here",
  "tag_name": "urgent"
}

// REMINDER_SENT event
{
  "reminder_id": "uuid-here",
  "channels": ["email", "in_app"],
  "delivery_status": "success"
}
```

---

## Database Migrations

### Migration Order

1. **003_add_advanced_task_fields.py** - Add new columns to tasks table
2. **004_create_tags_table.py** - Create tags and task_tags tables
3. **005_create_reminders_table.py** - Create reminders table
4. **006_create_recurring_patterns.py** - Create recurring_patterns table
5. **007_create_saved_filters.py** - Create saved_filters table
6. **008_create_task_events.py** - Create task_events table
7. **009_add_search_indexes.py** - Add full-text search indexes and triggers

### Migration 003: Add Advanced Task Fields

```python
"""Add due_date, priority, version, recurrence_parent_id to tasks

Revision ID: 003
Revises: 002
Create Date: 2026-05-01
"""

def upgrade():
    # Add new columns
    op.add_column('tasks', sa.Column('due_date', sa.DateTime(), nullable=True))
    op.add_column('tasks', sa.Column('priority', sa.String(10), nullable=True))
    op.add_column('tasks', sa.Column('version', sa.Integer(), nullable=False, server_default='1'))
    op.add_column('tasks', sa.Column('recurrence_parent_id', postgresql.UUID(as_uuid=True), nullable=True))
    
    # Add foreign key for recurrence_parent_id
    op.create_foreign_key(
        'fk_tasks_recurrence_parent',
        'tasks', 'tasks',
        ['recurrence_parent_id'], ['id'],
        ondelete='SET NULL'
    )
    
    # Add indexes
    op.create_index('ix_tasks_due_date', 'tasks', ['due_date'])
    op.create_index('ix_tasks_priority', 'tasks', ['priority'])
    op.create_index('ix_tasks_user_due_date', 'tasks', ['user_id', 'due_date'])
    op.create_index('ix_tasks_user_priority', 'tasks', ['user_id', 'priority'])

def downgrade():
    op.drop_index('ix_tasks_user_priority', 'tasks')
    op.drop_index('ix_tasks_user_due_date', 'tasks')
    op.drop_index('ix_tasks_priority', 'tasks')
    op.drop_index('ix_tasks_due_date', 'tasks')
    op.drop_constraint('fk_tasks_recurrence_parent', 'tasks', type_='foreignkey')
    op.drop_column('tasks', 'recurrence_parent_id')
    op.drop_column('tasks', 'version')
    op.drop_column('tasks', 'priority')
    op.drop_column('tasks', 'due_date')
```

### Migration 009: Add Search Indexes

```python
"""Add full-text search support

Revision ID: 009
Revises: 008
Create Date: 2026-05-01
"""

def upgrade():
    # Add tsvector column
    op.add_column('tasks', sa.Column('search_vector', TSVECTOR, nullable=True))
    
    # Create GIN index
    op.create_index(
        'ix_tasks_search',
        'tasks',
        ['search_vector'],
        postgresql_using='gin'
    )
    
    # Create trigger to auto-update search_vector
    op.execute("""
        CREATE TRIGGER tasks_search_update
        BEFORE INSERT OR UPDATE ON tasks
        FOR EACH ROW EXECUTE FUNCTION
        tsvector_update_trigger(
            search_vector,
            'pg_catalog.english',
            title,
            description
        );
    """)
    
    # Populate existing rows
    op.execute("""
        UPDATE tasks
        SET search_vector = to_tsvector('english', COALESCE(title, '') || ' ' || COALESCE(description, ''));
    """)

def downgrade():
    op.execute("DROP TRIGGER IF EXISTS tasks_search_update ON tasks;")
    op.drop_index('ix_tasks_search', 'tasks')
    op.drop_column('tasks', 'search_vector')
```

---

## Query Patterns

### Common Queries

**1. Get tasks with due dates this week**:
```python
from datetime import datetime, timedelta

start_of_week = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
end_of_week = start_of_week + timedelta(days=7)

tasks = session.exec(
    select(Task)
    .where(Task.user_id == user_id)
    .where(Task.due_date >= start_of_week)
    .where(Task.due_date < end_of_week)
    .order_by(Task.due_date)
).all()
```

**2. Search tasks with filters**:
```python
query = select(Task).where(Task.user_id == user_id)

# Full-text search
if search_query:
    query = query.where(
        Task.search_vector.op('@@')(func.to_tsquery('english', search_query))
    )

# Filter by priority
if priorities:
    query = query.where(Task.priority.in_(priorities))

# Filter by tags
if tag_ids:
    query = query.join(TaskTag).where(TaskTag.tag_id.in_(tag_ids))

# Filter by completion status
if completed is not None:
    query = query.where(Task.completed == completed)

# Sort
if sort_by == 'due_date':
    query = query.order_by(Task.due_date.asc() if sort_order == 'asc' else Task.due_date.desc())

tasks = session.exec(query).all()
```

**3. Get pending reminders**:
```python
now = datetime.utcnow()
five_minutes_later = now + timedelta(minutes=5)

reminders = session.exec(
    select(Reminder)
    .where(Reminder.status == ReminderStatus.PENDING)
    .where(Reminder.reminder_time >= now)
    .where(Reminder.reminder_time < five_minutes_later)
).all()
```

**4. Generate recurring task instances**:
```python
from dateutil.rrule import rrulestr

pattern = session.exec(
    select(RecurringPattern)
    .where(RecurringPattern.id == pattern_id)
).first()

# Parse rrule and generate instances
rrule = rrulestr(pattern.rrule_string, dtstart=pattern.start_date)
instances = list(rrule[:90])  # Generate next 90 instances

for instance_date in instances:
    # Create task instance with recurrence_parent_id
    task = Task(
        user_id=pattern.user_id,
        title=parent_task.title,
        description=parent_task.description,
        due_date=instance_date,
        priority=parent_task.priority,
        recurrence_parent_id=pattern.task_id
    )
    session.add(task)
```

---

## Performance Considerations

### Indexes

- **Composite indexes** on `(user_id, due_date)` and `(user_id, priority)` for filtered queries
- **GIN index** on `search_vector` for full-text search
- **B-tree indexes** on foreign keys for join performance
- **Partial indexes** for common filters (e.g., incomplete tasks)

### Query Optimization

- Use `select()` with explicit columns instead of `SELECT *`
- Limit result sets with pagination
- Use `joinedload()` for eager loading related entities
- Cache frequently accessed data (user tags, saved filters)

### Data Retention

- Task events: Retain for 90 days, then archive or delete
- Completed recurring instances: Retain for 30 days after completion
- Cancelled reminders: Delete after 7 days

---

## Data Model Status

✅ **Complete** - All entities defined with validation rules, relationships, and indexes  
✅ **Backward Compatible** - All new fields are nullable, existing queries unaffected  
✅ **Ready for Implementation** - Can proceed to API contract generation

**Next Step**: Generate API contracts in `contracts/` directory
