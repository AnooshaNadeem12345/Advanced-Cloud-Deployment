# Data Model: AI Chatbot Layer

**Feature**: 004-ai-chatbot
**Date**: 2026-04-07

## Entities

### Conversation

Represents a chat session between a user and the AI task assistant.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | `UUID` | PK, default `uuid4()` | Unique conversation identifier |
| `user_id` | `UUID` | NOT NULL, indexed | Owning user's ID — enforces user isolation |
| `created_at` | `datetime` | NOT NULL, default `utcnow()` | Conversation creation timestamp |
| `updated_at` | `datetime` | NOT NULL, default `utcnow`, onupdate `utcnow()` | Last message timestamp |

**Relationships**: One user → many conversations. One conversation → many messages.

**Validation Rules**:
- `user_id` must be a valid UUID
- `updated_at` is automatically refreshed on every message stored

**SQLModel Definition** (planned):
```python
class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(..., nullable=False, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"onupdate": datetime.utcnow})
```

---

### Message

Represents a single exchange (user or assistant) within a conversation.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | `UUID` | PK, default `uuid4()` | Unique message identifier |
| `user_id` | `UUID` | NOT NULL, indexed | Owning user's ID — enforces user isolation |
| `conversation_id` | `UUID` | NOT NULL, FK → `conversations.id`, indexed | Parent conversation |
| `role` | `str` | NOT NULL, enum: `"user"` \| `"assistant"` | Message sender role |
| `content` | `str` | NOT NULL, max 10000 chars | Message text content |
| `created_at` | `datetime` | NOT NULL, default `utcnow()` | Message creation timestamp |

**Relationships**: Many messages → one conversation. Each message belongs to exactly one conversation.

**Validation Rules**:
- `role` must be exactly `"user"` or `"assistant"`
- `content` must be non-empty, max 10,000 characters
- `conversation_id` must reference an existing conversation owned by the same user
- `user_id` on the message must match the `user_id` on the parent conversation

**SQLModel Definition** (planned):
```python
class Message(SQLModel, table=True):
    __tablename__ = "messages"
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(..., nullable=False, index=True)
    conversation_id: UUID = Field(..., nullable=False, index=True, foreign_key="conversations.id")
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1, max_length=10000)
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

---

### Task (Existing — from Spec 1)

No schema changes. MCP tools read and mutate existing `tasks` table records. All operations filter by `user_id` (Constitution Principle V + VIII).

---

## State Transitions

### Conversation Lifecycle
```
[Created] ── user sends message ──▶ [Active] ── user sends more messages ──▶ [Active]
     ▲                                                                        │
     └──────────────── user starts new conversation ─────────────────────────┘
```

### Message Lifecycle
```
[Stored] — immutable — never updated or deleted (append-only log)
```

---

## Database Migration Plan

**Migration**: `002_create_conversations_and_messages_tables.py`

1. Create `conversations` table with columns: `id`, `user_id`, `created_at`, `updated_at`
2. Create `messages` table with columns: `id`, `user_id`, `conversation_id`, `role`, `content`, `created_at`
3. Add foreign key: `messages.conversation_id → conversations.id`
4. Add indexes: `conversations(user_id)`, `messages(user_id)`, `messages(conversation_id)`
5. No changes to `tasks` table

---

## Indexing Strategy

| Table | Index | Purpose |
|-------|-------|---------|
| `conversations` | `(user_id)` | Fast lookup of all conversations for a user |
| `messages` | `(conversation_id)` | Fast history fetch for a specific conversation |
| `messages` | `(user_id)` | User isolation enforcement at query level |
| `tasks` (existing) | `(user_id)` | Already indexed — reused by MCP tools |
