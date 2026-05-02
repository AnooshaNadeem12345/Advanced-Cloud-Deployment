# Tasks: Advanced Task Management Features

**Input**: Design documents from `/specs/005-advanced-task-features/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Tests are NOT explicitly requested in the specification, so test tasks are excluded per template guidelines.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4, US5)
- Include exact file paths in descriptions

## Path Conventions

- **Web app structure**: `backend/src/`, `frontend/src/`
- Paths follow existing project structure from Specs 001-004

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency installation

- [X] T001 Install backend dependencies: redis==5.0.1, apscheduler==3.10.4, python-socketio==5.11.0, python-dateutil==2.8.2, sendgrid==6.11.0
- [X] T002 Install frontend dependencies: socket.io-client@4.7.2, date-fns@3.0.0, react-datepicker@4.25.0
- [X] T003 [P] Add environment variables to backend/.env: REDIS_URL, SENDGRID_API_KEY, SENDGRID_FROM_EMAIL, FCM_SERVER_KEY, ENABLE_BACKGROUND_JOBS, ENABLE_REALTIME_EVENTS
- [X] T004 [P] Add environment variables to frontend/.env.local: NEXT_PUBLIC_WEBSOCKET_URL, NEXT_PUBLIC_ENABLE_REALTIME
- [ ] T005 Setup Redis server (Docker or local installation) and verify connection

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database Migrations

- [X] T006 Create migration 003_add_advanced_task_fields.py: Add due_date, priority, version, recurrence_parent_id columns to tasks table in backend/alembic/versions/
- [X] T007 Create migration 004_create_tags_table.py: Create tags and task_tags tables in backend/alembic/versions/
- [X] T008 Create migration 005_create_reminders_table.py: Create reminders table in backend/alembic/versions/
- [X] T009 Create migration 006_create_recurring_patterns.py: Create recurring_patterns table in backend/alembic/versions/
- [X] T010 Create migration 007_create_saved_filters.py: Create saved_filters table in backend/alembic/versions/
- [X] T011 Create migration 008_create_task_events.py: Create task_events table in backend/alembic/versions/
- [X] T012 Create migration 009_add_search_indexes.py: Add search_vector column and GIN index to tasks table in backend/alembic/versions/
- [ ] T013 Run all migrations: alembic upgrade head and verify schema (requires valid DATABASE_URL in .env)

### Core Models

- [X] T014 [P] Extend Task model in backend/src/models/task.py: Add due_date, priority, recurrence_parent_id, version, search_vector fields
- [X] T015 [P] Create Tag model in backend/src/models/tag.py with name, color, user_id fields
- [X] T016 [P] Create Reminder model in backend/src/models/reminder.py with reminder_time, channels, status fields
- [X] T017 [P] Create RecurringPattern model in backend/src/models/recurring_pattern.py with frequency, interval, rrule_string fields
- [X] T018 [P] Create SavedFilter model in backend/src/models/saved_filter.py with name, filter_criteria fields
- [X] T019 [P] Create TaskEvent model in backend/src/models/task_event.py with event_type, event_data fields

### Infrastructure Services

- [X] T020 Create EventPublisher service in backend/src/events/publisher.py for Redis Streams integration
- [X] T021 Create EventConsumer service in backend/src/events/consumer.py for consuming events
- [X] T022 Create event schemas in backend/src/events/schemas.py: TaskCreatedEvent, TaskUpdatedEvent, etc.
- [X] T023 Create WebSocketManager in backend/src/websocket/manager.py for Socket.IO connection management
- [X] T024 Create WebSocket handlers in backend/src/websocket/handlers.py for real-time updates
- [X] T025 Create APScheduler configuration in backend/src/background/scheduler.py
- [X] T026 Update backend/src/core/config.py: Add Redis, SendGrid, FCM configuration settings
- [X] T027 Update backend/src/main.py: Mount Socket.IO app, initialize background scheduler, setup event publisher

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Due Dates and Reminders (Priority: P1) 🎯 MVP

**Goal**: Users can set due dates on tasks and receive timely reminders through multiple channels (in-app, email, push)

**Independent Test**: Create a task with a due date, set reminder for "1 day before", verify reminder is delivered at the correct time through configured channels

### Backend Implementation

- [ ] T028 [P] [US1] Create ReminderRepository in backend/src/repositories/reminder_repository.py with CRUD operations filtered by user_id
- [ ] T029 [P] [US1] Extend TaskRepository in backend/src/repositories/task_repository.py: Add methods for due_date queries
- [ ] T030 [US1] Create ReminderService in backend/src/services/reminder_service.py: Calculate reminder times, handle relative offsets
- [ ] T031 [US1] Create NotificationService in backend/src/services/notification_service.py: Send via in-app, email (SendGrid), push (FCM)
- [ ] T032 [US1] Extend TaskService in backend/src/services/task_service.py: Add due_date validation and reminder recalculation logic
- [ ] T033 [US1] Create reminder delivery job in backend/src/background/reminder_jobs.py: Query pending reminders, send notifications
- [ ] T034 [US1] Create API route PATCH /api/{user_id}/tasks/{task_id}/due-date in backend/src/api/routes.py
- [ ] T035 [US1] Create API routes for reminders in backend/src/api/reminders.py: POST, GET, DELETE, PATCH (snooze)
- [ ] T036 [US1] Register reminder job with APScheduler to run every minute
- [ ] T037 [US1] Publish task.due_date_set event when due date is added

### Frontend Implementation

- [ ] T038 [P] [US1] Create DueDatePicker component in frontend/src/components/tasks/due-date-picker.tsx with date/time selection
- [ ] T039 [P] [US1] Create ReminderConfig component in frontend/src/components/tasks/reminder-config.tsx for setting reminders
- [ ] T040 [P] [US1] Create date utility functions in frontend/src/lib/date-utils.ts for formatting and parsing
- [ ] T041 [US1] Extend TaskForm component in frontend/src/components/tasks/task-form.tsx: Add due date and reminder fields
- [ ] T042 [US1] Extend TaskItem component in frontend/src/components/tasks/task-item.tsx: Display due date with overdue indicator
- [ ] T043 [US1] Create useReminders hook in frontend/src/hooks/use-reminders.ts for reminder management
- [ ] T044 [US1] Extend api-client in frontend/src/lib/api-client.ts: Add setDueDate, addReminder, deleteReminder methods
- [ ] T045 [US1] Extend Task type in frontend/src/types/task.ts: Add due_date, reminders fields
- [ ] T046 [US1] Create Reminder type in frontend/src/types/reminder.ts

### MCP Tools (AI Chatbot Integration)

- [ ] T047 [P] [US1] Create set_due_date MCP tool in backend/src/mcp/tools/set_due_date.py
- [ ] T048 [P] [US1] Create add_reminder MCP tool in backend/src/mcp/tools/add_reminder.py
- [ ] T049 [US1] Register new MCP tools in backend/src/mcp/server.py

**Checkpoint**: User Story 1 complete - users can set due dates and receive reminders

---

## Phase 4: User Story 2 - Task Priorities and Tags (Priority: P2)

**Goal**: Users can assign priority levels and tags to tasks for better organization and categorization

**Independent Test**: Create tasks with different priorities (high, medium, low), create tags with colors, assign multiple tags to tasks, filter by priority and tags

### Backend Implementation

- [ ] T050 [P] [US2] Create TagRepository in backend/src/repositories/tag_repository.py with CRUD operations and user_id filtering
- [ ] T051 [US2] Create TagService in backend/src/services/tag_service.py: Handle tag creation, renaming, deletion, merge duplicates
- [ ] T052 [US2] Extend TaskService in backend/src/services/task_service.py: Add priority validation and tag association logic
- [ ] T053 [US2] Create API routes for tags in backend/src/api/tags.py: GET, POST, PUT, DELETE /api/{user_id}/tags
- [ ] T054 [US2] Create API route PATCH /api/{user_id}/tasks/{task_id}/priority in backend/src/api/routes.py
- [ ] T055 [US2] Create API routes POST/DELETE /api/{user_id}/tasks/{task_id}/tags in backend/src/api/routes.py
- [ ] T056 [US2] Publish task.priority_changed and task.tag_added events

### Frontend Implementation

- [ ] T057 [P] [US2] Create PrioritySelector component in frontend/src/components/tasks/priority-selector.tsx with visual indicators
- [ ] T058 [P] [US2] Create TagInput component in frontend/src/components/tasks/tag-input.tsx with autocomplete
- [ ] T059 [P] [US2] Create TagManager component in frontend/src/components/tasks/tag-manager.tsx for tag CRUD
- [ ] T060 [P] [US2] Create TagBadge component in frontend/src/components/ui/tag-badge.tsx for displaying tags
- [ ] T061 [P] [US2] Create PriorityBadge component in frontend/src/components/ui/priority-badge.tsx
- [ ] T062 [US2] Extend TaskForm component: Add priority selector and tag input fields
- [ ] T063 [US2] Extend TaskItem component: Display priority badge and tags
- [ ] T064 [US2] Create useTags hook in frontend/src/hooks/use-tags.ts for tag management
- [ ] T065 [US2] Extend api-client: Add setPriority, getTags, createTag, updateTag, deleteTag, addTagsToTask methods
- [ ] T066 [US2] Create Tag type in frontend/src/types/tag.ts
- [ ] T067 [US2] Extend Task type: Add priority and tags fields

### MCP Tools

- [ ] T068 [P] [US2] Create set_priority MCP tool in backend/src/mcp/tools/set_priority.py
- [ ] T069 [P] [US2] Create add_tag MCP tool in backend/src/mcp/tools/add_tag.py
- [ ] T070 [US2] Register new MCP tools in backend/src/mcp/server.py

**Checkpoint**: User Story 2 complete - users can organize tasks with priorities and tags

---

## Phase 5: User Story 3 - Recurring Tasks (Priority: P3)

**Goal**: Users can create tasks that repeat on a schedule (daily, weekly, monthly, custom) to automate routine tasks

**Independent Test**: Create a recurring task with "every Monday at 9 AM" pattern, verify instances are generated automatically, complete one instance and verify others remain pending

### Backend Implementation

- [ ] T071 [P] [US3] Create RecurringPatternRepository in backend/src/repositories/recurring_pattern_repository.py
- [ ] T072 [US3] Create RecurringTaskService in backend/src/services/recurring_task_service.py: Generate instances using dateutil.rrule
- [ ] T073 [US3] Create recurring task generation job in backend/src/background/recurring_jobs.py: Generate instances up to 90 days ahead
- [ ] T074 [US3] Create API route POST /api/{user_id}/tasks/recurring in backend/src/api/routes.py
- [ ] T075 [US3] Create API routes for managing recurring series: PUT (update pattern), DELETE (stop series)
- [ ] T076 [US3] Register recurring job with APScheduler to run every hour
- [ ] T077 [US3] Publish task.recurring_instance_generated events

### Frontend Implementation

- [ ] T078 [P] [US3] Create RecurringConfig component in frontend/src/components/tasks/recurring-config.tsx with pattern selection
- [ ] T079 [US3] Create recurring task creation modal with pattern presets (daily, weekly, monthly)
- [ ] T080 [US3] Extend TaskItem component: Show recurring indicator and link to parent series
- [ ] T081 [US3] Extend api-client: Add createRecurringTask, updateRecurrencePattern, deleteRecurringSeries methods
- [ ] T082 [US3] Create RecurringPattern type in frontend/src/types/task.ts

**Checkpoint**: User Story 3 complete - users can create and manage recurring tasks

---

## Phase 6: User Story 4 - Advanced Search, Filter, and Sort (Priority: P4)

**Goal**: Users can quickly find specific tasks among hundreds using full-text search, filters, and sorting

**Independent Test**: Create diverse tasks (various priorities, tags, due dates), search by keyword, apply multiple filters (priority + tags + date range), sort by due date, save filter as "Smart List"

### Backend Implementation

- [ ] T083 [P] [US4] Create SavedFilterRepository in backend/src/repositories/saved_filter_repository.py
- [ ] T084 [US4] Create SearchService in backend/src/services/search_service.py: Implement PostgreSQL full-text search with filters
- [ ] T085 [US4] Extend TaskRepository: Add search, filter, and sort methods with PostgreSQL FTS
- [ ] T086 [US4] Create API route GET /api/{user_id}/tasks/search in backend/src/api/search.py with query parameters
- [ ] T087 [US4] Create API routes for saved filters in backend/src/api/search.py: GET, POST, PUT, DELETE /api/{user_id}/filters
- [ ] T088 [US4] Implement predefined smart filters: "Today", "This Week", "Overdue", "High Priority"

### Frontend Implementation

- [ ] T089 [P] [US4] Create SearchBar component in frontend/src/components/tasks/search-bar.tsx with debounced input
- [ ] T090 [P] [US4] Create FilterPanel component in frontend/src/components/tasks/filter-panel.tsx with multi-select filters
- [ ] T091 [P] [US4] Create SortDropdown component in frontend/src/components/tasks/sort-dropdown.tsx
- [ ] T092 [P] [US4] Create SavedFilters component in frontend/src/components/tasks/saved-filters.tsx for managing saved views
- [ ] T093 [US4] Extend TaskList component: Integrate search, filter, and sort controls
- [ ] T094 [US4] Create useSearch hook in frontend/src/hooks/use-search.ts for search state management
- [ ] T095 [US4] Extend api-client: Add searchTasks, getSavedFilters, createSavedFilter, deleteSavedFilter methods
- [ ] T096 [US4] Create Filter type in frontend/src/types/filter.ts

### MCP Tools

- [ ] T097 [US4] Create search_tasks MCP tool in backend/src/mcp/tools/search_tasks.py
- [ ] T098 [US4] Register search_tasks tool in backend/src/mcp/server.py

**Checkpoint**: User Story 4 complete - users can find and organize tasks at scale

---

## Phase 7: User Story 5 - Real-Time Updates and Event Notifications (Priority: P5)

**Goal**: Task list updates in real-time across all devices, ensuring users always have current information

**Independent Test**: Open app on two devices, create task on device A, verify it appears on device B within 2 seconds without refresh. Test offline mode: make changes offline, reconnect, verify sync

### Backend Implementation

- [ ] T099 [P] [US5] Create TaskEventRepository in backend/src/repositories/task_event_repository.py for event logging
- [ ] T100 [US5] Extend EventPublisher: Implement Redis Streams publishing for all task events
- [ ] T101 [US5] Extend EventConsumer: Implement Redis Streams consumption with consumer groups
- [ ] T102 [US5] Extend WebSocketManager: Implement per-user rooms and connection tracking in Redis
- [ ] T103 [US5] Extend WebSocket handlers: Broadcast events to user rooms on task changes
- [ ] T104 [US5] Implement event replay capability for recovering from failures
- [ ] T105 [US5] Add event ordering with sequence numbers to prevent race conditions
- [ ] T106 [US5] Extend all task operations (create, update, delete, complete) to publish events
- [ ] T107 [US5] Create WebSocket endpoint /ws with JWT authentication

### Frontend Implementation

- [ ] T108 [P] [US5] Create WebSocketClient in frontend/src/lib/websocket-client.ts with auto-reconnect
- [ ] T109 [US5] Create useRealtime hook in frontend/src/hooks/use-realtime.ts for WebSocket connection management
- [ ] T110 [US5] Extend useTasks hook: Subscribe to real-time events and update state automatically
- [ ] T111 [US5] Implement offline queue in frontend: Store changes locally when offline
- [ ] T112 [US5] Implement sync logic: Apply queued changes on reconnect with conflict detection
- [ ] T113 [US5] Add optimistic UI updates with rollback on failure
- [ ] T114 [US5] Add connection status indicator in UI (online/offline/syncing)
- [ ] T115 [US5] Handle version conflicts using Last-Write-Wins strategy

**Checkpoint**: User Story 5 complete - real-time synchronization working across devices

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T116 [P] Update API documentation in backend/docs/ with all new endpoints
- [ ] T117 [P] Update frontend README.md with new features and environment variables
- [ ] T118 [P] Add error boundaries in frontend for graceful error handling
- [ ] T119 [P] Implement rate limiting on search and filter endpoints
- [ ] T120 [P] Add monitoring metrics: reminder delivery rate, recurring task generation latency, search performance
- [ ] T121 [P] Add logging for all background jobs and event processing
- [ ] T122 [P] Optimize database queries with EXPLAIN ANALYZE
- [ ] T123 [P] Add database connection pooling configuration
- [ ] T124 [P] Implement feature flags for gradual rollout: ENABLE_REMINDERS, ENABLE_RECURRING, ENABLE_REALTIME
- [ ] T125 Run quickstart.md validation: Test all 5 phases manually
- [ ] T126 Performance testing: Load test search endpoint (1000 requests)
- [ ] T127 Performance testing: WebSocket connection test (1000 concurrent connections)
- [ ] T128 Security audit: Verify user isolation on all new endpoints
- [ ] T129 Update CLAUDE.md or project documentation with architecture changes
- [ ] T130 Create deployment guide for Redis, background jobs, and WebSocket server

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - User Story 1 (P1): Can start after Foundational - No dependencies on other stories
  - User Story 2 (P2): Can start after Foundational - No dependencies on other stories
  - User Story 3 (P3): Can start after Foundational - No dependencies on other stories
  - User Story 4 (P4): Can start after Foundational - No dependencies on other stories
  - User Story 5 (P5): Can start after Foundational - Integrates with all stories but independently testable
- **Polish (Phase 8)**: Depends on all desired user stories being complete

### User Story Dependencies

All user stories are **independently implementable** after Foundational phase:

```
Setup (Phase 1)
    ↓
Foundational (Phase 2) ← CRITICAL BLOCKER
    ↓
    ├─→ User Story 1 (P1) - Due Dates & Reminders
    ├─→ User Story 2 (P2) - Priorities & Tags
    ├─→ User Story 3 (P3) - Recurring Tasks
    ├─→ User Story 4 (P4) - Search & Filters
    └─→ User Story 5 (P5) - Real-Time Updates
    ↓
Polish (Phase 8)
```

### Within Each User Story

- Backend models before services
- Services before API routes
- Backend complete before frontend (or parallel if team capacity allows)
- MCP tools after backend services
- Core implementation before integration

### Parallel Opportunities

**Setup Phase**:
- T003 and T004 (environment variables) can run in parallel

**Foundational Phase**:
- T014-T019 (all models) can run in parallel
- T020-T024 (infrastructure services) can run in parallel after models

**User Story 1**:
- T028 and T029 (repositories) can run in parallel
- T038, T039, T040 (frontend components) can run in parallel
- T047 and T048 (MCP tools) can run in parallel

**User Story 2**:
- T057, T058, T059, T060, T061 (frontend components) can run in parallel
- T068 and T069 (MCP tools) can run in parallel

**User Story 3**:
- T078 (frontend component) can run in parallel with backend work

**User Story 4**:
- T089, T090, T091, T092 (frontend components) can run in parallel

**User Story 5**:
- T099 and T108 (backend/frontend) can run in parallel
- T109-T115 (frontend tasks) can run sequentially but independently

**Polish Phase**:
- T116-T124 (documentation, monitoring, optimization) can run in parallel

**Multiple User Stories**:
- Once Foundational is complete, all 5 user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# After Foundational phase completes, launch User Story 1 tasks in parallel:

# Backend repositories (parallel):
Task T028: "Create ReminderRepository in backend/src/repositories/reminder_repository.py"
Task T029: "Extend TaskRepository in backend/src/repositories/task_repository.py"

# Frontend components (parallel):
Task T038: "Create DueDatePicker component in frontend/src/components/tasks/due-date-picker.tsx"
Task T039: "Create ReminderConfig component in frontend/src/components/tasks/reminder-config.tsx"
Task T040: "Create date utility functions in frontend/src/lib/date-utils.ts"

# MCP tools (parallel):
Task T047: "Create set_due_date MCP tool in backend/src/mcp/tools/set_due_date.py"
Task T048: "Create add_reminder MCP tool in backend/src/mcp/tools/add_reminder.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T005)
2. Complete Phase 2: Foundational (T006-T027) - CRITICAL
3. Complete Phase 3: User Story 1 (T028-T049)
4. **STOP and VALIDATE**: Test User Story 1 independently using quickstart.md
5. Deploy/demo if ready

**MVP Deliverable**: Users can set due dates and receive reminders - core value delivered

### Incremental Delivery

1. **Foundation** (Phases 1-2): Setup + Database + Infrastructure → ~2 weeks
2. **MVP** (Phase 3): User Story 1 → Test → Deploy → ~1 week
3. **Increment 2** (Phase 4): User Story 2 → Test → Deploy → ~1 week
4. **Increment 3** (Phase 5): User Story 3 → Test → Deploy → ~1 week
5. **Increment 4** (Phase 6): User Story 4 → Test → Deploy → ~1 week
6. **Increment 5** (Phase 7): User Story 5 → Test → Deploy → ~1 week
7. **Polish** (Phase 8): Cross-cutting improvements → ~1 week

**Total Estimated Time**: 8 weeks for all features

### Parallel Team Strategy

With 3 developers after Foundational phase completes:

- **Developer A**: User Story 1 (P1) - Due Dates & Reminders
- **Developer B**: User Story 2 (P2) - Priorities & Tags
- **Developer C**: User Story 4 (P4) - Search & Filters

Then:
- **Developer A**: User Story 3 (P3) - Recurring Tasks
- **Developer B**: User Story 5 (P5) - Real-Time Updates
- **All**: Phase 8 - Polish

**Parallel Estimated Time**: 4-5 weeks for all features

---

## Task Summary

**Total Tasks**: 130 tasks

**Tasks by Phase**:
- Phase 1 (Setup): 5 tasks
- Phase 2 (Foundational): 22 tasks
- Phase 3 (User Story 1 - P1): 22 tasks
- Phase 4 (User Story 2 - P2): 21 tasks
- Phase 5 (User Story 3 - P3): 12 tasks
- Phase 6 (User Story 4 - P4): 16 tasks
- Phase 7 (User Story 5 - P5): 17 tasks
- Phase 8 (Polish): 15 tasks

**Parallel Opportunities**: 45 tasks marked [P] can run in parallel within their phase

**Independent Stories**: All 5 user stories can be implemented and tested independently after Foundational phase

**MVP Scope**: Phases 1-3 (49 tasks) deliver core value (due dates and reminders)

---

## Notes

- [P] tasks = different files, no dependencies within phase
- [Story] label maps task to specific user story for traceability
- Each user story is independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- All tasks include exact file paths for clarity
- Tests are excluded per specification (not explicitly requested)
- Follow quickstart.md for testing each phase
- Use feature flags for gradual rollout in production
