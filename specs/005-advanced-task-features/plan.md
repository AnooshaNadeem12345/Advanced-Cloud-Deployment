# Implementation Plan: Advanced Task Management Features

**Branch**: `005-advanced-task-features` | **Date**: 2026-05-01 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `/specs/005-advanced-task-features/spec.md`

## Summary

This feature extends the existing task management system with advanced capabilities including due dates with multi-channel reminders, priority levels, flexible tagging, recurring task automation, powerful search/filter/sort functionality, and real-time cross-device synchronization through event-driven architecture.

**Primary Requirements**:
- Due dates and configurable reminders (in-app, email, push) with 99.5% delivery reliability
- Priority levels (High, Medium, Low, None) and custom tags with colors
- Recurring tasks with flexible patterns (daily, weekly, monthly, custom)
- Full-text search with filtering and sorting across multiple attributes
- Real-time updates propagated to all connected clients within 2 seconds
- Event-driven architecture for scalability and asynchronous processing

**Technical Approach**:
- Extend existing SQLModel schema with new tables (tags, reminders, saved_filters, task_events, recurring_patterns)
- Add new fields to tasks table (due_date, priority, recurrence_parent_id)
- Implement background job scheduler for reminder delivery and recurring task generation
- Add message broker (Redis Streams or Kafka) for event publishing and real-time updates
- Implement WebSocket connections for real-time client updates
- Use PostgreSQL full-text search with GIN indexes for search functionality
- Maintain backward compatibility with existing task API (Spec 001)

## Technical Context

**Language/Version**: Python 3.12 (backend), TypeScript 5.x (frontend)  
**Primary Dependencies**: 
- Backend: FastAPI 0.109+, SQLModel 0.0.21+, asyncpg 0.29+, APScheduler 3.10+ (background jobs), redis 5.0+ or aiokafka 0.10+ (message broker), python-socketio 5.11+ (WebSocket)
- Frontend: Next.js 16+, React 19, socket.io-client 4.7+ (WebSocket), date-fns 3.0+ (date handling)

**Storage**: Neon Serverless PostgreSQL with schema extensions (5 new tables, 3 new columns on tasks)  
**Testing**: pytest (backend unit/integration), pytest-asyncio (async tests), React Testing Library (frontend)  
**Target Platform**: Linux server (backend), Web browsers (frontend), Kubernetes deployment  
**Project Type**: Web application (separate backend/frontend)  
**Performance Goals**: 
- Task list rendering: <500ms for 1,000 tasks
- Search queries: <1s for 10,000 tasks
- Real-time event propagation: <2s
- Reminder processing: 100,000 notifications/hour
- API response time: <200ms p95

**Constraints**: 
- Backward compatibility: No breaking changes to existing task API
- User isolation: All queries filtered by user_id
- Neon connection limits: Max 100 concurrent connections
- Real-time: WebSocket connections must scale to 10,000 concurrent users
- Offline support: Changes must queue locally and sync on reconnect

**Scale/Scope**: 
- 10,000 concurrent users
- 10,000 tasks per user
- 100,000 reminder notifications per hour
- 1,000 task operations per second during peak load

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### ✅ I. Independent Specifications
**Status**: PASS  
**Rationale**: This feature extends Spec 001 (Task API) without modifying its core contracts. New endpoints are additive. Existing task CRUD operations remain unchanged. Frontend extensions are isolated to new components.

### ✅ II. Separation of Concerns
**Status**: PASS  
**Rationale**: Backend owns business logic (reminder scheduling, recurring task generation, event publishing). Frontend owns UI (date pickers, tag management, filter UI). Authentication layer remains unchanged.

### ✅ III. Service Communication
**Status**: PASS  
**Rationale**: All communication via REST APIs. New endpoints follow existing patterns. Event-driven architecture uses message broker (not direct service calls). No cross-service database access.

### ✅ IV. Layered Backend Structure
**Status**: PASS  
**Rationale**: Maintains Routes → Services → Repositories → Database. New services: ReminderService, RecurringTaskService, TagService, SearchService. New repositories: TagRepository, ReminderRepository, SavedFilterRepository. No ORM queries in routes.

### ✅ V. User Ownership Enforcement
**Status**: PASS  
**Rationale**: All new queries filtered by user_id. Tags, reminders, saved filters, and task events all include user_id foreign keys. Repository layer enforces isolation.

### ✅ VI. Structured Error Handling
**Status**: PASS  
**Rationale**: All async operations use try/except with standardized error responses. Background jobs include retry logic with exponential backoff. Event processing includes dead letter queues.

### ✅ VII. AI Chatbot Architecture
**Status**: PASS  
**Rationale**: Existing AI chatbot (Spec 004) will be extended with new MCP tools for advanced features. New tools: set_due_date, add_reminder, set_priority, add_tag, create_recurring_task. All tools filter by user_id.

### ✅ VIII. MCP Tool Governance
**Status**: PASS  
**Rationale**: New MCP tools follow existing pattern. Each tool validates user_id and filters database queries. Tools map to new capabilities: set_due_date, add_reminder, set_priority, add_tag, search_tasks.

### ✅ IX. Conversation Persistence
**Status**: PASS  
**Rationale**: No changes to conversation persistence. Existing chat endpoint continues to store all messages. New MCP tools integrate seamlessly with existing agent runner.

### Constitution Compliance Summary
**Overall Status**: ✅ PASS - All principles satisfied  
**Violations**: None  
**Justifications Required**: None

## Project Structure

### Documentation (this feature)

```text
specs/005-advanced-task-features/
├── plan.md              # This file
├── spec.md              # Feature specification (completed)
├── research.md          # Phase 0: Technology research and decisions
├── data-model.md        # Phase 1: Database schema and entity relationships
├── quickstart.md        # Phase 1: Developer setup and testing guide
├── contracts/           # Phase 1: API contracts
│   ├── tasks-extended.openapi.yaml      # Extended task endpoints
│   ├── tags.openapi.yaml                # Tag management endpoints
│   ├── reminders.openapi.yaml           # Reminder configuration endpoints
│   ├── search.openapi.yaml              # Search and filter endpoints
│   └── events.schema.json               # Event message schemas
├── checklists/
│   └── requirements.md  # Specification quality checklist (completed)
└── tasks.md             # Phase 2: Implementation tasks (created by /sp.tasks)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   ├── task.py                      # [EXTEND] Add due_date, priority, recurrence fields
│   │   ├── tag.py                       # [NEW] Tag entity
│   │   ├── reminder.py                  # [NEW] Reminder entity
│   │   ├── saved_filter.py              # [NEW] SavedFilter entity
│   │   ├── task_event.py                # [NEW] TaskEvent entity
│   │   └── recurring_pattern.py         # [NEW] RecurringPattern entity
│   ├── repositories/
│   │   ├── task_repository.py           # [EXTEND] Add search, filter, sort methods
│   │   ├── tag_repository.py            # [NEW] Tag CRUD operations
│   │   ├── reminder_repository.py       # [NEW] Reminder CRUD operations
│   │   ├── saved_filter_repository.py   # [NEW] SavedFilter CRUD operations
│   │   └── task_event_repository.py     # [NEW] Event logging operations
│   ├── services/
│   │   ├── task_service.py              # [EXTEND] Add due date, priority, tag logic
│   │   ├── tag_service.py               # [NEW] Tag management business logic
│   │   ├── reminder_service.py          # [NEW] Reminder scheduling and delivery
│   │   ├── recurring_task_service.py    # [NEW] Recurring task generation
│   │   ├── search_service.py            # [NEW] Search and filter logic
│   │   └── event_service.py             # [NEW] Event publishing and handling
│   ├── api/
│   │   ├── routes.py                    # [EXTEND] Add new task endpoints
│   │   ├── tags.py                      # [NEW] Tag management routes
│   │   ├── reminders.py                 # [NEW] Reminder configuration routes
│   │   ├── search.py                    # [NEW] Search and filter routes
│   │   └── events.py                    # [NEW] WebSocket event handlers
│   ├── background/
│   │   ├── scheduler.py                 # [NEW] APScheduler configuration
│   │   ├── reminder_jobs.py             # [NEW] Reminder delivery jobs
│   │   └── recurring_jobs.py            # [NEW] Recurring task generation jobs
│   ├── events/
│   │   ├── publisher.py                 # [NEW] Event publishing to message broker
│   │   ├── consumer.py                  # [NEW] Event consumption and processing
│   │   └── schemas.py                   # [NEW] Event message schemas
│   ├── websocket/
│   │   ├── manager.py                   # [NEW] WebSocket connection management
│   │   └── handlers.py                  # [NEW] Real-time update handlers
│   ├── mcp/
│   │   └── tools/
│   │       ├── set_due_date.py          # [NEW] MCP tool for setting due dates
│   │       ├── add_reminder.py          # [NEW] MCP tool for adding reminders
│   │       ├── set_priority.py          # [NEW] MCP tool for setting priority
│   │       ├── add_tag.py               # [NEW] MCP tool for adding tags
│   │       └── search_tasks.py          # [NEW] MCP tool for searching tasks
│   └── core/
│       ├── config.py                    # [EXTEND] Add new environment variables
│       └── database.py                  # [EXTEND] Add search indexes
├── alembic/
│   └── versions/
│       ├── 003_add_advanced_task_fields.py      # [NEW] Add due_date, priority to tasks
│       ├── 004_create_tags_table.py             # [NEW] Create tags and task_tags tables
│       ├── 005_create_reminders_table.py        # [NEW] Create reminders table
│       ├── 006_create_recurring_patterns.py     # [NEW] Create recurring_patterns table
│       ├── 007_create_saved_filters.py          # [NEW] Create saved_filters table
│       ├── 008_create_task_events.py            # [NEW] Create task_events table
│       └── 009_add_search_indexes.py            # [NEW] Add GIN indexes for search
└── tests/
    ├── unit/
    │   ├── test_tag_service.py          # [NEW] Tag service tests
    │   ├── test_reminder_service.py     # [NEW] Reminder service tests
    │   ├── test_recurring_service.py    # [NEW] Recurring task service tests
    │   └── test_search_service.py       # [NEW] Search service tests
    └── integration/
        ├── test_tags_api.py             # [NEW] Tag API integration tests
        ├── test_reminders_api.py        # [NEW] Reminder API integration tests
        ├── test_search_api.py           # [NEW] Search API integration tests
        └── test_realtime_events.py      # [NEW] Real-time event tests

frontend/
├── src/
│   ├── components/
│   │   ├── tasks/
│   │   │   ├── task-form.tsx            # [EXTEND] Add due date, priority, tag fields
│   │   │   ├── task-item.tsx            # [EXTEND] Display due date, priority, tags
│   │   │   ├── task-list.tsx            # [EXTEND] Add sort and filter controls
│   │   │   ├── due-date-picker.tsx      # [NEW] Date/time picker component
│   │   │   ├── priority-selector.tsx    # [NEW] Priority selection component
│   │   │   ├── tag-input.tsx            # [NEW] Tag input with autocomplete
│   │   │   ├── tag-manager.tsx          # [NEW] Tag management modal
│   │   │   ├── reminder-config.tsx      # [NEW] Reminder configuration component
│   │   │   ├── recurring-config.tsx     # [NEW] Recurring task configuration
│   │   │   ├── search-bar.tsx           # [NEW] Search input with filters
│   │   │   ├── filter-panel.tsx         # [NEW] Advanced filter panel
│   │   │   ├── sort-dropdown.tsx        # [NEW] Sort options dropdown
│   │   │   └── saved-filters.tsx        # [NEW] Saved filter management
│   │   └── ui/
│   │       ├── date-picker.tsx          # [NEW] Reusable date picker
│   │       ├── tag-badge.tsx            # [NEW] Tag display badge
│   │       └── priority-badge.tsx       # [NEW] Priority indicator badge
│   ├── hooks/
│   │   ├── use-tasks.ts                 # [EXTEND] Add search, filter, sort state
│   │   ├── use-tags.ts                  # [NEW] Tag management hook
│   │   ├── use-reminders.ts             # [NEW] Reminder configuration hook
│   │   ├── use-search.ts                # [NEW] Search and filter hook
│   │   └── use-realtime.ts              # [NEW] WebSocket connection hook
│   ├── lib/
│   │   ├── api-client.ts                # [EXTEND] Add new API methods
│   │   ├── websocket-client.ts          # [NEW] WebSocket connection manager
│   │   └── date-utils.ts                # [NEW] Date formatting and parsing utilities
│   └── types/
│       ├── task.ts                      # [EXTEND] Add new task fields
│       ├── tag.ts                       # [NEW] Tag type definitions
│       ├── reminder.ts                  # [NEW] Reminder type definitions
│       └── filter.ts                    # [NEW] Filter and sort type definitions
└── tests/
    └── components/
        ├── due-date-picker.test.tsx     # [NEW] Date picker tests
        ├── tag-input.test.tsx           # [NEW] Tag input tests
        └── search-bar.test.tsx          # [NEW] Search bar tests
```

**Structure Decision**: Web application structure (Option 2) with separate backend and frontend directories. This matches the existing project structure established in Specs 001-004. New code extends existing directories rather than creating new top-level projects.

## Complexity Tracking

> No violations of constitution principles. This section is not applicable.

## Phase 0: Research & Technology Decisions

### Research Areas

1. **Message Broker Selection** (Redis Streams vs Kafka vs Dapr Pub/Sub)
2. **Background Job Scheduler** (APScheduler vs Celery vs Temporal)
3. **WebSocket Implementation** (Socket.IO vs native WebSockets vs Server-Sent Events)
4. **Search Implementation** (PostgreSQL full-text vs Elasticsearch vs Meilisearch)
5. **Recurring Task Pattern Library** (dateutil.rrule vs custom implementation)
6. **Notification Delivery** (Email service, push notification service)
7. **Offline Synchronization Strategy** (Operational Transform vs CRDT vs Last-Write-Wins)

### Research Deliverable

See [research.md](./research.md) for detailed analysis of each technology choice, including:
- Decision made
- Rationale and tradeoffs
- Alternatives considered
- Integration approach
- Performance implications
- Cost considerations

## Phase 1: Design Artifacts

### 1. Data Model Design

**Deliverable**: [data-model.md](./data-model.md)

**Contents**:
- Extended Task entity with new fields (due_date, priority, recurrence_parent_id)
- Tag entity (name, color, user_id)
- TaskTag junction table (many-to-many relationship)
- Reminder entity (task_id, reminder_time, reminder_offset, channels, status)
- RecurringPattern entity (task_id, frequency, interval, days, end_date)
- SavedFilter entity (user_id, name, filter_criteria, is_default)
- TaskEvent entity (event_type, task_id, user_id, event_data, timestamp)
- Entity relationships and foreign keys
- Validation rules and constraints
- Index strategy for performance

### 2. API Contracts

**Deliverable**: [contracts/](./contracts/) directory with OpenAPI specifications

**Files**:
- `tasks-extended.openapi.yaml` - Extended task endpoints (PATCH for due date, priority, tags)
- `tags.openapi.yaml` - Tag CRUD endpoints (GET, POST, PUT, DELETE /api/{user_id}/tags)
- `reminders.openapi.yaml` - Reminder configuration (POST, GET, DELETE /api/{user_id}/tasks/{task_id}/reminders)
- `search.openapi.yaml` - Search and filter endpoints (GET /api/{user_id}/tasks/search)
- `events.schema.json` - Event message schemas for real-time updates

**Endpoint Summary**:
- `PATCH /api/{user_id}/tasks/{id}/due-date` - Set or update due date
- `POST /api/{user_id}/tasks/{id}/reminders` - Add reminder configuration
- `PATCH /api/{user_id}/tasks/{id}/priority` - Set priority level
- `POST /api/{user_id}/tasks/{id}/tags` - Add tags to task
- `DELETE /api/{user_id}/tasks/{id}/tags/{tag_id}` - Remove tag from task
- `GET /api/{user_id}/tags` - List user's tags
- `POST /api/{user_id}/tags` - Create new tag
- `PUT /api/{user_id}/tags/{id}` - Update tag (name, color)
- `DELETE /api/{user_id}/tags/{id}` - Delete tag
- `POST /api/{user_id}/tasks/recurring` - Create recurring task series
- `GET /api/{user_id}/tasks/search` - Search with filters and sort
- `POST /api/{user_id}/filters` - Save filter configuration
- `GET /api/{user_id}/filters` - List saved filters
- `WebSocket /ws` - Real-time event stream

### 3. Developer Quickstart

**Deliverable**: [quickstart.md](./quickstart.md)

**Contents**:
- Environment setup (new environment variables)
- Database migration steps
- Running background job scheduler
- Starting message broker (Redis or Kafka)
- Testing reminder delivery
- Testing recurring task generation
- Testing real-time updates
- Manual testing scenarios for each user story

## Phase 2: Task Generation

**Note**: Phase 2 (task generation) is handled by the `/sp.tasks` command, not `/sp.plan`.

After completing Phase 0 (research) and Phase 1 (design), run:
```bash
/sp.tasks
```

This will generate `tasks.md` with:
- Dependency-ordered implementation tasks
- Acceptance criteria for each task
- Test requirements
- Estimated complexity

## Implementation Strategy

### Phased Rollout

**Phase A: Foundation (P1 - Due Dates & Reminders)**
1. Database schema extensions (migrations 003-005)
2. Backend services and repositories for due dates and reminders
3. API endpoints for due date and reminder management
4. Background job scheduler setup
5. Reminder delivery implementation
6. Frontend UI for due date picker and reminder configuration
7. Integration testing

**Phase B: Organization (P2 - Priorities & Tags)**
1. Database schema for tags (migration 004)
2. Backend services and repositories for tags and priorities
3. API endpoints for tag management
4. Frontend UI for priority selector and tag input
5. Tag management modal
6. Integration testing

**Phase C: Automation (P3 - Recurring Tasks)**
1. Database schema for recurring patterns (migration 006)
2. Backend service for recurring task generation
3. Background job for instance generation
4. API endpoints for recurring task configuration
5. Frontend UI for recurrence configuration
6. Integration testing

**Phase D: Discovery (P4 - Search, Filter, Sort)**
1. Database search indexes (migration 009)
2. Backend search service with full-text search
3. API endpoints for search and saved filters
4. Frontend search bar and filter panel
5. Saved filter management
6. Integration testing

**Phase E: Real-Time (P5 - Events & Synchronization)**
1. Message broker setup (Redis Streams or Kafka)
2. Event publishing service
3. Event consumer service
4. WebSocket connection manager
5. Frontend WebSocket client
6. Real-time update handlers
7. Offline synchronization logic
8. Integration testing

### Backward Compatibility Strategy

- All new fields on tasks table are nullable (due_date, priority, recurrence_parent_id)
- Existing task API endpoints continue to work without changes
- New endpoints are additive (no breaking changes to existing contracts)
- Frontend gracefully handles tasks without new fields (shows defaults)
- Database migrations are reversible for safe rollback

### Testing Strategy

**Unit Tests**:
- Service layer logic (reminder calculation, recurring pattern generation, search filtering)
- Repository layer queries (user isolation, filtering, sorting)
- Event publishing and consumption
- Date/time utilities and timezone handling

**Integration Tests**:
- API endpoint contracts (request/response validation)
- Database operations (CRUD with new fields)
- Background job execution (reminder delivery, recurring task generation)
- WebSocket connection and message delivery

**End-to-End Tests**:
- Complete user flows for each user story
- Real-time synchronization across multiple clients
- Offline mode and conflict resolution
- Reminder delivery through multiple channels

### Performance Optimization

- Database indexes on frequently queried fields (due_date, priority, user_id + due_date composite)
- GIN indexes for full-text search on title and description
- Connection pooling for database and message broker
- Caching for frequently accessed data (user tags, saved filters)
- Batch processing for recurring task generation
- Rate limiting on search and filter endpoints

### Monitoring and Observability

- Metrics: reminder delivery success rate, recurring task generation latency, search query performance
- Logging: all background job executions, event publishing/consumption, WebSocket connections
- Alerts: reminder delivery failures, recurring task generation failures, high search latency
- Dashboards: real-time connection count, event throughput, background job queue depth

## Risk Mitigation

### Technical Risks

1. **Event Ordering and Consistency**
   - Mitigation: Use message broker with ordering guarantees (Kafka partitions or Redis Streams)
   - Implement idempotent event handlers
   - Add sequence numbers to events for ordering verification

2. **Reminder Delivery Reliability**
   - Mitigation: Implement retry logic with exponential backoff
   - Store delivery status in database for audit
   - Use dead letter queue for failed deliveries
   - Provide user-visible delivery confirmation

3. **Recurring Task Generation Performance**
   - Mitigation: Generate instances in batches during off-peak hours
   - Limit advance generation to 90 days
   - Use database indexes on recurrence fields
   - Monitor job execution time and adjust batch size

4. **Search Performance at Scale**
   - Mitigation: Implement PostgreSQL full-text search with GIN indexes
   - Add query timeout limits
   - Consider Elasticsearch if PostgreSQL proves insufficient
   - Cache common search queries

5. **Real-Time Connection Management**
   - Mitigation: Use connection pooling and load balancing
   - Implement connection heartbeat and automatic reconnection
   - Set maximum connection limits per user
   - Monitor connection count and resource usage

### Operational Risks

1. **Increased Infrastructure Costs**
   - Mitigation: Monitor resource usage closely
   - Implement auto-scaling with appropriate limits
   - Use cost-effective message broker (Redis Streams vs Kafka)
   - Optimize database queries to reduce connection time

2. **Migration Complexity**
   - Mitigation: Test migrations thoroughly on staging environment
   - Perform migrations during maintenance windows
   - Implement rollback procedures
   - Use feature flags for gradual rollout

## Dependencies

### Internal Dependencies
- Spec 001 (Task API) - extends existing task model and API
- Spec 002 (Authentication) - uses existing JWT authentication
- Spec 004 (AI Chatbot) - extends with new MCP tools

### External Dependencies
- Message broker service (Redis or Kafka)
- Email service for reminder notifications (SendGrid, AWS SES, or similar)
- Push notification service (Firebase Cloud Messaging or similar)
- Background job scheduler (APScheduler or Celery)

### Infrastructure Requirements
- Additional database connections for background jobs
- Message broker deployment (Redis or Kafka cluster)
- WebSocket server capacity (10,000 concurrent connections)
- Increased storage for event logs and task history

## Next Steps

1. **Complete Phase 0**: Generate [research.md](./research.md) with technology decisions
2. **Complete Phase 1**: Generate design artifacts (data-model.md, contracts/, quickstart.md)
3. **Run `/sp.tasks`**: Generate implementation tasks with dependencies
4. **Begin Implementation**: Start with Phase A (Due Dates & Reminders)
5. **Iterative Testing**: Test each phase before moving to the next

---

**Plan Status**: ✅ Ready for Phase 0 (Research)  
**Constitution Compliance**: ✅ All principles satisfied  
**Next Command**: Begin research phase or proceed to `/sp.tasks` if research is complete
