# Research: Advanced Task Management Features

**Feature**: 005-advanced-task-features  
**Date**: 2026-05-01  
**Status**: Complete

## Overview

This document captures technology research and decisions for implementing advanced task management features including due dates, reminders, priorities, tags, recurring tasks, search/filter/sort, and real-time synchronization.

## Research Areas

### 1. Message Broker Selection

**Decision**: Redis Streams

**Rationale**:
- Already using Redis for caching in the existing infrastructure
- Lower operational complexity than Kafka (no ZooKeeper, simpler deployment)
- Sufficient throughput for target scale (10,000 concurrent users, 1,000 ops/sec)
- Native support for consumer groups and message acknowledgment
- Excellent Python async support via `redis.asyncio`
- Cost-effective for current scale (single Redis instance can handle load)
- Supports message persistence and replay for event sourcing
- Simpler to deploy on Kubernetes than Kafka cluster

**Alternatives Considered**:

| Option | Pros | Cons | Why Not Chosen |
|--------|------|------|----------------|
| **Apache Kafka** | Industry standard, massive scale, strong ordering guarantees, rich ecosystem | High operational complexity, requires ZooKeeper, overkill for current scale, higher infrastructure cost | Over-engineered for 10K users; Redis Streams provides sufficient guarantees at lower complexity |
| **Dapr Pub/Sub** | Cloud-agnostic, multiple backend options, built-in retry/DLQ | Additional abstraction layer, learning curve, less mature than Redis/Kafka | Adds unnecessary abstraction when Redis Streams meets requirements directly |
| **RabbitMQ** | Mature, flexible routing, good Python support | More complex than Redis Streams, additional service to manage | Redis Streams simpler and already in stack |

**Integration Approach**:
- Use `redis.asyncio` library for async operations
- Create dedicated streams for different event types: `task:events`, `reminder:events`
- Implement consumer groups for parallel processing
- Use XACK for message acknowledgment
- Set MAXLEN to prevent unbounded growth (retain last 10,000 events per stream)
- Implement dead letter queue pattern for failed messages

**Performance Implications**:
- Redis Streams can handle 100,000+ messages/second on modest hardware
- Sub-millisecond latency for message publishing
- Consumer group parallelism enables horizontal scaling
- Memory usage: ~1KB per message, 10,000 messages = ~10MB per stream

**Cost Considerations**:
- Reuses existing Redis infrastructure (no additional service)
- Minimal memory overhead for event streams
- Can scale vertically before needing Redis cluster

---

### 2. Background Job Scheduler

**Decision**: APScheduler with AsyncIO executor

**Rationale**:
- Lightweight and embeds directly in FastAPI application (no separate worker process)
- Native async/await support with AsyncIOScheduler
- Sufficient for current requirements (reminder delivery, recurring task generation)
- Simple deployment (no message broker required for job distribution)
- Built-in job persistence to database (PostgreSQL jobstore)
- Cron-like scheduling with flexible intervals
- Easy to test and debug (runs in same process as API)

**Alternatives Considered**:

| Option | Pros | Cons | Why Not Chosen |
|--------|------|------|----------------|
| **Celery** | Industry standard, distributed task queue, rich features, horizontal scaling | Requires message broker (Redis/RabbitMQ), separate worker processes, more complex deployment | Over-engineered for current scale; APScheduler sufficient for scheduled jobs |
| **Temporal** | Workflow orchestration, durable execution, excellent for complex workflows | Heavy infrastructure, steep learning curve, overkill for simple scheduled jobs | Too complex for reminder delivery and recurring task generation |
| **Dramatiq** | Simpler than Celery, good async support | Still requires message broker and separate workers | APScheduler's in-process model simpler for current needs |

**Integration Approach**:
- Use `AsyncIOScheduler` with PostgreSQL jobstore for persistence
- Schedule jobs on application startup
- Reminder delivery job: runs every minute, queries reminders due in next 5 minutes
- Recurring task generation job: runs every hour, generates instances for next 90 days
- Use job coalescing to prevent duplicate executions
- Implement graceful shutdown to complete running jobs

**Performance Implications**:
- In-process execution means no network overhead for job dispatch
- Can handle 1,000+ scheduled jobs without performance impact
- Database queries for job persistence are minimal (only on job add/remove)
- Memory usage: ~1KB per scheduled job

**Cost Considerations**:
- No additional infrastructure required
- Minimal CPU overhead (jobs run only when scheduled)
- Database storage for job persistence negligible

**Scaling Strategy**:
- Current approach sufficient for 10,000 users
- If scale exceeds single-instance capacity, migrate to Celery with Redis backend
- Feature flag to switch between APScheduler and Celery without code changes

---

### 3. WebSocket Implementation

**Decision**: Socket.IO (python-socketio + socket.io-client)

**Rationale**:
- Automatic fallback to long-polling when WebSocket unavailable
- Built-in reconnection logic with exponential backoff
- Room/namespace support for efficient message routing (per-user rooms)
- Excellent browser compatibility (works in all modern browsers)
- Strong Python async support via `python-socketio`
- Easy integration with FastAPI via `socketio.ASGIApp`
- Client library handles connection state management automatically

**Alternatives Considered**:

| Option | Pros | Cons | Why Not Chosen |
|--------|------|------|----------------|
| **Native WebSockets** | Lower overhead, simpler protocol, no additional library | No automatic reconnection, no fallback mechanism, manual connection management | Socket.IO's automatic reconnection and fallback worth the overhead |
| **Server-Sent Events (SSE)** | Simpler than WebSocket, HTTP-based, good browser support | Unidirectional (server to client only), no binary support, connection limits | Need bidirectional communication for acknowledgments |
| **GraphQL Subscriptions** | Integrates with GraphQL API, type-safe | Requires GraphQL infrastructure, more complex setup | Not using GraphQL; REST API established |

**Integration Approach**:
- Mount Socket.IO ASGI app on `/socket.io` path
- Authenticate connections using JWT token from query parameter
- Create per-user rooms: `user:{user_id}`
- Emit events to user rooms when tasks change
- Client subscribes to user room on connection
- Implement heartbeat/ping-pong for connection health monitoring
- Store active connections in Redis for multi-instance support

**Performance Implications**:
- Each WebSocket connection: ~10KB memory overhead
- 10,000 concurrent connections: ~100MB memory
- Message broadcast to 10,000 clients: <100ms
- Redis pub/sub for cross-instance message routing

**Cost Considerations**:
- Minimal CPU overhead (event-driven I/O)
- Memory scales linearly with connection count
- Redis pub/sub for multi-instance coordination (already in stack)

**Scaling Strategy**:
- Single instance can handle 10,000 connections
- Use Redis pub/sub for multi-instance deployments
- Sticky sessions not required (clients reconnect automatically)
- Horizontal scaling via load balancer with WebSocket support

---

### 4. Search Implementation

**Decision**: PostgreSQL Full-Text Search with GIN indexes

**Rationale**:
- No additional infrastructure required (uses existing Neon PostgreSQL)
- GIN indexes provide fast full-text search (<100ms for 10,000 tasks)
- Supports ranking, highlighting, and phrase search
- Integrates seamlessly with existing SQLModel queries
- Sufficient for target scale (10,000 tasks per user)
- Neon Serverless PostgreSQL includes full-text search capabilities
- Can combine full-text search with structured filters (priority, tags, dates)

**Alternatives Considered**:

| Option | Pros | Cons | Why Not Chosen |
|--------|------|------|----------------|
| **Elasticsearch** | Purpose-built for search, advanced features, excellent performance at scale | Additional infrastructure, operational complexity, cost, overkill for current scale | PostgreSQL FTS sufficient for 10K tasks; can migrate later if needed |
| **Meilisearch** | Fast, easy to use, good developer experience, typo tolerance | Additional service to manage, data synchronization complexity | PostgreSQL FTS meets requirements without additional service |
| **Typesense** | Fast, typo-tolerant, good for small-medium datasets | Additional service, data sync, less mature than Elasticsearch | PostgreSQL FTS simpler for current needs |

**Integration Approach**:
- Add `tsvector` column to tasks table for search index
- Create GIN index on tsvector column
- Use PostgreSQL `to_tsvector()` and `to_tsquery()` functions
- Update tsvector on task insert/update via trigger or application code
- Combine full-text search with structured filters using SQLModel
- Implement search ranking using `ts_rank()` function
- Support phrase search and prefix matching

**SQL Example**:
```sql
-- Add tsvector column
ALTER TABLE tasks ADD COLUMN search_vector tsvector;

-- Create GIN index
CREATE INDEX idx_tasks_search ON tasks USING GIN(search_vector);

-- Update trigger
CREATE TRIGGER tasks_search_update BEFORE INSERT OR UPDATE ON tasks
FOR EACH ROW EXECUTE FUNCTION
  tsvector_update_trigger(search_vector, 'pg_catalog.english', title, description);

-- Search query
SELECT * FROM tasks
WHERE user_id = $1
  AND search_vector @@ to_tsquery('english', $2)
ORDER BY ts_rank(search_vector, to_tsquery('english', $2)) DESC;
```

**Performance Implications**:
- GIN index size: ~30% of indexed text size
- Search query time: <100ms for 10,000 tasks
- Index update on insert/update: <10ms overhead
- Memory usage: GIN index loaded into shared buffers (managed by PostgreSQL)

**Cost Considerations**:
- No additional infrastructure cost
- Minimal storage overhead for GIN indexes
- Neon Serverless PostgreSQL includes full-text search at no extra cost

**Migration Path**:
- Start with PostgreSQL FTS
- Monitor search performance and user feedback
- If search latency exceeds 1 second or users need advanced features (typo tolerance, faceted search), migrate to Elasticsearch
- Feature flag to switch between PostgreSQL FTS and Elasticsearch

---

### 5. Recurring Task Pattern Library

**Decision**: python-dateutil (rrule)

**Rationale**:
- Industry-standard library for recurrence rules (RFC 5545 iCalendar standard)
- Handles complex patterns: daily, weekly, monthly, yearly, custom intervals
- Supports exceptions (skip specific dates) and inclusions (add specific dates)
- Excellent timezone support via `pytz` integration
- Well-tested and maintained (part of dateutil package)
- Handles edge cases: leap years, DST transitions, month-end dates
- Can serialize recurrence rules to string format for database storage

**Alternatives Considered**:

| Option | Pros | Cons | Why Not Chosen |
|--------|------|------|----------------|
| **Custom Implementation** | Full control, no external dependency, tailored to exact needs | High complexity, edge case handling, timezone issues, maintenance burden | Reinventing the wheel; dateutil.rrule battle-tested |
| **Croniter** | Simple cron-like syntax, lightweight | Limited to cron patterns, no support for complex recurrence (e.g., "last Friday of month") | dateutil.rrule more flexible for user-facing recurrence |
| **APScheduler Triggers** | Integrated with job scheduler | Tied to APScheduler, not suitable for generating task instances in advance | Need to generate instances independently of job execution |

**Integration Approach**:
- Store recurrence pattern as JSON in `recurring_patterns` table
- Use `rrule` to generate task instances up to 90 days in advance
- Background job runs hourly to generate new instances
- Support common patterns via UI presets (daily, weekly, monthly)
- Allow advanced users to specify custom rrule strings
- Handle timezone conversions using user's timezone preference

**Pattern Examples**:
```python
from dateutil.rrule import rrule, DAILY, WEEKLY, MONTHLY, MO, FR

# Daily at 9 AM
rrule(DAILY, dtstart=datetime(2026, 5, 1, 9, 0), count=90)

# Every Monday, Wednesday, Friday
rrule(WEEKLY, dtstart=datetime(2026, 5, 1), byweekday=(MO, WE, FR))

# 15th of each month
rrule(MONTHLY, dtstart=datetime(2026, 5, 15), bymonthday=15)

# Last Friday of each month
rrule(MONTHLY, dtstart=datetime(2026, 5, 1), byweekday=FR(-1))
```

**Performance Implications**:
- Generating 90 days of instances: <10ms per recurring task
- Memory usage: minimal (iterator-based generation)
- Database inserts: batch insert for efficiency

**Cost Considerations**:
- No additional cost (standard Python library)
- Minimal CPU overhead for instance generation

---

### 6. Notification Delivery Services

**Decision**: Multi-channel approach with pluggable providers

**Channels**:
1. **In-App Notifications**: Store in database, display in UI (no external service)
2. **Email**: SendGrid (primary), AWS SES (fallback)
3. **Push Notifications**: Firebase Cloud Messaging (FCM)

**Rationale**:
- In-app notifications: No external dependency, always available, instant delivery
- Email: SendGrid has generous free tier (100 emails/day), excellent deliverability, simple API
- Push: FCM is free, supports web push, iOS, and Android, reliable delivery

**Email Provider Selection**:

| Provider | Free Tier | Deliverability | API Quality | Why Chosen |
|----------|-----------|----------------|-------------|------------|
| **SendGrid** | 100/day | Excellent | Excellent | Best free tier, great docs, reliable |
| **AWS SES** | 62,000/month (if in EC2) | Excellent | Good | Fallback option, requires AWS account |
| **Mailgun** | 5,000/month | Good | Good | Backup option if SendGrid unavailable |

**Push Notification Selection**:

| Provider | Cost | Platform Support | Why Chosen |
|----------|------|------------------|------------|
| **Firebase Cloud Messaging** | Free | Web, iOS, Android | Industry standard, free, reliable |
| **OneSignal** | Free tier available | Web, iOS, Android | Alternative if FCM unavailable |

**Integration Approach**:
- Abstract notification delivery behind service interface
- Implement provider-specific adapters (SendGridAdapter, FCMAdapter)
- Store notification preferences in user settings
- Retry failed deliveries with exponential backoff
- Log all delivery attempts for audit trail
- Provide user opt-out for each channel

**Performance Implications**:
- Async delivery (non-blocking)
- Batch email sending for efficiency
- Rate limiting to respect provider limits

**Cost Considerations**:
- SendGrid free tier: 100 emails/day = 3,000/month (sufficient for MVP)
- FCM: Free unlimited
- Upgrade to paid tier when exceeding free limits

---

### 7. Offline Synchronization Strategy

**Decision**: Last-Write-Wins (LWW) with conflict detection

**Rationale**:
- Simplest conflict resolution strategy for task management use case
- Most task operations are non-conflicting (different tasks or different fields)
- Conflicts are rare in single-user task management
- Easy to implement and reason about
- Provides acceptable user experience for 95% of cases
- Can upgrade to more sophisticated strategy (OT or CRDT) if needed

**Alternatives Considered**:

| Strategy | Pros | Cons | Why Not Chosen |
|----------|------|------|----------------|
| **Operational Transform (OT)** | Handles concurrent edits gracefully, preserves all changes | Complex implementation, requires operation history, overkill for task management | Too complex for current needs; LWW sufficient |
| **CRDT (Conflict-free Replicated Data Types)** | Automatic conflict resolution, mathematically sound | Complex implementation, larger payload size, learning curve | Over-engineered for single-user task management |
| **Manual Conflict Resolution** | User has full control, no data loss | Poor user experience, requires UI for conflict resolution | LWW provides better UX for rare conflicts |

**Integration Approach**:
- Add `version` field to tasks table (incremented on each update)
- Add `last_modified_at` timestamp to tasks table
- Client includes version in update requests
- Server checks version before applying update
- If version mismatch, return 409 Conflict with current server state
- Client can retry with latest version or show conflict UI
- For offline changes, queue operations with timestamps
- On reconnect, apply operations in timestamp order
- If conflict detected, use last-write-wins (most recent timestamp)

**Conflict Detection**:
```python
# Server-side update logic
def update_task(task_id, user_id, updates, client_version):
    task = get_task(task_id, user_id)
    
    if task.version != client_version:
        # Conflict detected
        return {
            "status": "conflict",
            "server_version": task.version,
            "server_data": task.to_dict(),
            "client_version": client_version
        }
    
    # No conflict, apply update
    task.update(updates)
    task.version += 1
    task.last_modified_at = datetime.utcnow()
    save_task(task)
    
    return {"status": "success", "version": task.version}
```

**Performance Implications**:
- Minimal overhead (version check is simple integer comparison)
- No additional storage beyond version field
- Conflict resolution is fast (no complex merging logic)

**User Experience**:
- 95% of operations succeed without conflicts
- Rare conflicts resolved automatically (last write wins)
- User notified if their change was overwritten
- Option to view conflict history in future enhancement

**Migration Path**:
- Start with LWW
- Monitor conflict frequency
- If conflicts become common (>5% of operations), upgrade to OT or CRDT
- Feature flag to switch strategies without code rewrite

---

## Technology Stack Summary

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| **Message Broker** | Redis Streams | Lightweight, already in stack, sufficient scale |
| **Background Jobs** | APScheduler | In-process, simple deployment, sufficient for scheduled jobs |
| **WebSocket** | Socket.IO | Auto-reconnect, fallback, excellent browser support |
| **Search** | PostgreSQL FTS | No additional infrastructure, sufficient performance |
| **Recurrence** | python-dateutil (rrule) | Industry standard, handles edge cases, RFC 5545 compliant |
| **Email** | SendGrid | Best free tier, excellent deliverability |
| **Push Notifications** | Firebase Cloud Messaging | Free, reliable, multi-platform |
| **Offline Sync** | Last-Write-Wins | Simple, sufficient for single-user tasks |

## Implementation Priorities

1. **Phase A (P1)**: Due dates, reminders, APScheduler, SendGrid integration
2. **Phase B (P2)**: Priorities, tags, PostgreSQL FTS
3. **Phase C (P3)**: Recurring tasks, dateutil.rrule
4. **Phase D (P4)**: Advanced search, filters, saved filters
5. **Phase E (P5)**: Real-time updates, Redis Streams, Socket.IO, offline sync

## Risk Mitigation

### Scalability Concerns
- **Current decisions sufficient for 10,000 users**
- **Migration paths identified for each component**
- **Feature flags enable switching technologies without code rewrite**

### Operational Complexity
- **Minimize new infrastructure (reuse Redis, PostgreSQL)**
- **In-process background jobs reduce deployment complexity**
- **Socket.IO handles connection management automatically**

### Cost Management
- **Leverage free tiers (SendGrid, FCM)**
- **No additional infrastructure costs (Redis, PostgreSQL already in stack)**
- **Monitor usage and upgrade to paid tiers as needed**

## Next Steps

1. ✅ Research complete - all technology decisions made
2. ⏭️ Proceed to Phase 1: Generate data-model.md
3. ⏭️ Proceed to Phase 1: Generate API contracts (contracts/)
4. ⏭️ Proceed to Phase 1: Generate quickstart.md
5. ⏭️ Run `/sp.tasks` to generate implementation tasks

---

**Research Status**: ✅ Complete  
**All Decisions Made**: Yes  
**Ready for Phase 1**: Yes
