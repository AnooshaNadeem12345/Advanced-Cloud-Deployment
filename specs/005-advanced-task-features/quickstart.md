# Quickstart Guide: Advanced Task Management Features

**Feature**: 005-advanced-task-features  
**Date**: 2026-05-01  
**Audience**: Developers implementing or testing this feature

## Overview

This guide provides step-by-step instructions for setting up the development environment, running database migrations, and testing advanced task management features including due dates, reminders, priorities, tags, recurring tasks, search/filter, and real-time updates.

## Prerequisites

- Python 3.12+ installed
- Node.js 20.0.0+ installed
- PostgreSQL database (Neon Serverless or local)
- Redis server (for message broker and caching)
- Existing project setup from Specs 001-004

## Environment Setup

### 1. Backend Environment Variables

Add the following to `backend/.env`:

```bash
# Existing variables (from Specs 001-004)
DATABASE_URL=postgresql://user:password@host.neon.tech/dbname?sslmode=require
BETTER_AUTH_SECRET=your-secret-key
BETTER_AUTH_URL=http://localhost:3000
FRONTEND_URL=http://localhost:3000
ENVIRONMENT=development
DEBUG=true
OPENROUTER_API_KEY=your-openrouter-api-key
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet

# New variables for advanced features
REDIS_URL=redis://localhost:6379/0
SENDGRID_API_KEY=your-sendgrid-api-key
SENDGRID_FROM_EMAIL=noreply@taskmanager.com
FCM_SERVER_KEY=your-firebase-server-key
ENABLE_BACKGROUND_JOBS=true
ENABLE_REALTIME_EVENTS=true
```

### 2. Frontend Environment Variables

Add the following to `frontend/.env.local`:

```bash
# Existing variables
NEXT_PUBLIC_API_URL=http://localhost:8000
BETTER_AUTH_URL=http://localhost:3000
BETTER_AUTH_SECRET=your-secret-key

# New variables for advanced features
NEXT_PUBLIC_WEBSOCKET_URL=ws://localhost:8000
NEXT_PUBLIC_ENABLE_REALTIME=true
```

### 3. Install Dependencies

**Backend**:
```bash
cd backend
pip install -r requirements.txt

# New dependencies for advanced features
pip install redis==5.0.1
pip install apscheduler==3.10.4
pip install python-socketio==5.11.0
pip install python-dateutil==2.8.2
pip install sendgrid==6.11.0
```

**Frontend**:
```bash
cd frontend
npm install

# New dependencies for advanced features
npm install socket.io-client@4.7.2
npm install date-fns@3.0.0
npm install react-datepicker@4.25.0
```

## Database Setup

### 1. Run Migrations

Execute migrations in order to create new tables and add columns:

```bash
cd backend

# Run all pending migrations
alembic upgrade head

# Verify migrations
alembic current
# Should show: 009 (head)
```

### 2. Verify Schema

Connect to your database and verify new tables exist:

```sql
-- Check new tables
\dt

-- Should see:
-- tags
-- task_tags
-- reminders
-- recurring_patterns
-- saved_filters
-- task_events

-- Check new columns on tasks table
\d tasks

-- Should see:
-- due_date (timestamp)
-- priority (varchar)
-- version (integer)
-- recurrence_parent_id (uuid)
-- search_vector (tsvector)
```

### 3. Verify Indexes

```sql
-- Check indexes
\di

-- Should see:
-- ix_tasks_due_date
-- ix_tasks_priority
-- ix_tasks_user_due_date
-- ix_tasks_user_priority
-- ix_tasks_search (GIN index)
-- ix_tags_user_id
-- ix_reminders_time_status
-- etc.
```

## Redis Setup

### 1. Start Redis Server

**Using Docker**:
```bash
docker run -d -p 6379:6379 redis:7-alpine
```

**Using local installation**:
```bash
redis-server
```

### 2. Verify Redis Connection

```bash
redis-cli ping
# Should return: PONG
```

## Running the Application

### 1. Start Backend Server

```bash
cd backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

**Verify startup logs**:
```
INFO:     Starting up Task Management API...
INFO:     Environment: development
INFO:     Initializing database tables...
INFO:     Starting background job scheduler...
INFO:     APScheduler started with 2 jobs
INFO:     Redis connection established
INFO:     WebSocket server initialized
INFO:     Task Management API started successfully
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 2. Start Frontend Server

```bash
cd frontend
npm run dev
```

**Verify startup**:
```
ready - started server on 0.0.0.0:3000, url: http://localhost:3000
```

### 3. Verify API Health

```bash
curl http://localhost:8000/health
```

**Expected response**:
```json
{
  "status": "healthy",
  "environment": "development",
  "features": {
    "background_jobs": true,
    "realtime_events": true,
    "search_enabled": true
  }
}
```

## Testing Features

### Phase A: Due Dates and Reminders

#### 1. Set Due Date on Task

```bash
# Create a task first
curl -X POST http://localhost:8000/api/{user_id}/tasks \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Review budget report",
    "description": "Q2 budget analysis"
  }'

# Set due date
curl -X PATCH http://localhost:8000/api/{user_id}/tasks/{task_id}/due-date \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "due_date": "2026-05-15T15:00:00Z"
  }'
```

**Expected response**:
```json
{
  "success": true,
  "data": {
    "id": "task-uuid",
    "title": "Review budget report",
    "due_date": "2026-05-15T15:00:00Z",
    "version": 2
  }
}
```

#### 2. Add Reminder

```bash
curl -X POST http://localhost:8000/api/{user_id}/tasks/{task_id}/reminders \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "reminder_offset": "-1 day",
    "channels": ["in_app", "email"]
  }'
```

**Expected response**:
```json
{
  "success": true,
  "data": {
    "id": "reminder-uuid",
    "task_id": "task-uuid",
    "reminder_time": "2026-05-14T15:00:00Z",
    "reminder_offset": "-1 day",
    "channels": ["in_app", "email"],
    "status": "pending"
  }
}
```

#### 3. Verify Reminder Delivery

**Check background job logs**:
```bash
# Watch backend logs for reminder processing
tail -f backend/logs/app.log | grep "reminder"
```

**Expected log entries**:
```
INFO: Reminder job started - checking pending reminders
INFO: Found 1 pending reminder(s) due in next 5 minutes
INFO: Sending reminder reminder-uuid via channels: ['in_app', 'email']
INFO: Reminder sent successfully - status: sent
```

**Check in-app notification**:
- Open frontend at http://localhost:3000/tasks
- Should see notification badge with reminder message

### Phase B: Priorities and Tags

#### 1. Set Task Priority

```bash
curl -X PATCH http://localhost:8000/api/{user_id}/tasks/{task_id}/priority \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "priority": "high"
  }'
```

#### 2. Create Tags

```bash
# Create "work" tag
curl -X POST http://localhost:8000/api/{user_id}/tags \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "work",
    "color": "#3B82F6"
  }'

# Create "urgent" tag
curl -X POST http://localhost:8000/api/{user_id}/tags \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "urgent",
    "color": "#EF4444"
  }'
```

#### 3. Add Tags to Task

```bash
curl -X POST http://localhost:8000/api/{user_id}/tasks/{task_id}/tags \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "tag_ids": ["work-tag-uuid", "urgent-tag-uuid"]
  }'
```

**Verify in UI**:
- Task should display with high priority badge (red)
- Task should show "work" and "urgent" tags with respective colors

### Phase C: Recurring Tasks

#### 1. Create Weekly Recurring Task

```bash
curl -X POST http://localhost:8000/api/{user_id}/tasks/recurring \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Weekly team meeting",
    "description": "Discuss project progress",
    "priority": "medium",
    "recurrence": {
      "frequency": "weekly",
      "interval": 1,
      "by_weekday": [0, 2, 4],
      "start_date": "2026-05-05T09:00:00Z"
    }
  }'
```

**Expected response**:
```json
{
  "success": true,
  "data": {
    "parent_task": {
      "id": "parent-uuid",
      "title": "Weekly team meeting"
    },
    "pattern": {
      "id": "pattern-uuid",
      "frequency": "weekly",
      "by_weekday": [0, 2, 4]
    },
    "instances_generated": 12
  }
}
```

#### 2. Verify Instance Generation

```bash
# List tasks to see generated instances
curl http://localhost:8000/api/{user_id}/tasks \
  -H "Authorization: Bearer {token}"
```

**Expected**: Should see 12 task instances with `recurrence_parent_id` set

#### 3. Check Background Job

**View logs**:
```bash
tail -f backend/logs/app.log | grep "recurring"
```

**Expected log entries**:
```
INFO: Recurring task job started
INFO: Processing recurring pattern pattern-uuid
INFO: Generated 3 new instances for next 7 days
INFO: Recurring task job completed
```

### Phase D: Search and Filters

#### 1. Full-Text Search

```bash
curl "http://localhost:8000/api/{user_id}/tasks/search?q=budget" \
  -H "Authorization: Bearer {token}"
```

**Expected**: Returns tasks with "budget" in title or description

#### 2. Filter by Priority and Tags

```bash
curl "http://localhost:8000/api/{user_id}/tasks/search?priority=high&tags=work-tag-uuid&completed=false" \
  -H "Authorization: Bearer {token}"
```

**Expected**: Returns only high-priority, incomplete tasks with "work" tag

#### 3. Sort by Due Date

```bash
curl "http://localhost:8000/api/{user_id}/tasks/search?sort_by=due_date&sort_order=asc" \
  -H "Authorization: Bearer {token}"
```

**Expected**: Returns tasks ordered by due date (earliest first)

#### 4. Save Filter

```bash
curl -X POST http://localhost:8000/api/{user_id}/filters \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "High Priority Work",
    "filter_criteria": {
      "priority": ["high"],
      "tags": ["work"],
      "completed": false,
      "sort_by": "due_date"
    },
    "is_default": false
  }'
```

### Phase E: Real-Time Updates

#### 1. Test WebSocket Connection

**Open browser console** at http://localhost:3000/tasks:

```javascript
// Check WebSocket connection status
console.log('WebSocket connected:', window.socketConnected);
// Should log: true
```

#### 2. Test Real-Time Sync

**Setup**:
1. Open http://localhost:3000/tasks in Browser A
2. Open http://localhost:3000/tasks in Browser B (same user)

**Test**:
1. Create a task in Browser A
2. Verify task appears in Browser B within 2 seconds (no refresh)

**Expected behavior**:
- Browser B receives WebSocket event
- Task list updates automatically
- No page refresh required

#### 3. Monitor WebSocket Events

**Backend logs**:
```bash
tail -f backend/logs/app.log | grep "websocket"
```

**Expected log entries**:
```
INFO: WebSocket client connected: user-uuid
INFO: Client joined room: user:user-uuid
INFO: Publishing event: task.created
INFO: Event delivered to 2 connected clients
```

#### 4. Test Offline Sync

**Setup**:
1. Open http://localhost:3000/tasks
2. Open browser DevTools → Network tab
3. Set network to "Offline"

**Test**:
1. Create a task while offline
2. Verify task appears in UI with "syncing" indicator
3. Set network back to "Online"
4. Verify task syncs to server within 5 seconds

**Expected behavior**:
- Task queued locally while offline
- Automatic sync on reconnect
- Success confirmation after sync

## Troubleshooting

### Issue: Migrations Fail

**Symptom**: `alembic upgrade head` fails with error

**Solution**:
```bash
# Check current migration version
alembic current

# If stuck, downgrade and re-upgrade
alembic downgrade -1
alembic upgrade head

# If still failing, check database connection
psql $DATABASE_URL -c "SELECT version();"
```

### Issue: Background Jobs Not Running

**Symptom**: Reminders not delivered, recurring tasks not generated

**Solution**:
```bash
# Check if APScheduler started
grep "APScheduler" backend/logs/app.log

# Verify ENABLE_BACKGROUND_JOBS=true in .env

# Restart backend server
# Jobs should start automatically on startup
```

### Issue: WebSocket Connection Fails

**Symptom**: Real-time updates not working

**Solution**:
```bash
# Check WebSocket endpoint
curl -i -N -H "Connection: Upgrade" \
  -H "Upgrade: websocket" \
  http://localhost:8000/socket.io/

# Should return 101 Switching Protocols

# Check CORS settings in backend/src/main.py
# Ensure frontend URL is in allowed origins

# Check browser console for errors
# Look for "WebSocket connection failed" messages
```

### Issue: Search Returns No Results

**Symptom**: Search query returns empty results despite matching tasks

**Solution**:
```sql
-- Check if search_vector is populated
SELECT id, title, search_vector FROM tasks LIMIT 5;

-- If search_vector is NULL, manually update
UPDATE tasks SET search_vector = to_tsvector('english', COALESCE(title, '') || ' ' || COALESCE(description, ''));

-- Verify GIN index exists
\di ix_tasks_search
```

### Issue: Reminder Emails Not Sending

**Symptom**: In-app reminders work, but emails not delivered

**Solution**:
```bash
# Verify SendGrid API key
echo $SENDGRID_API_KEY

# Test SendGrid connection
curl -X POST https://api.sendgrid.com/v3/mail/send \
  -H "Authorization: Bearer $SENDGRID_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "personalizations": [{"to": [{"email": "test@example.com"}]}],
    "from": {"email": "noreply@taskmanager.com"},
    "subject": "Test",
    "content": [{"type": "text/plain", "value": "Test"}]
  }'

# Check backend logs for email errors
grep "email" backend/logs/app.log
```

## Performance Testing

### Load Test: Search Performance

```bash
# Install Apache Bench
sudo apt-get install apache2-utils

# Test search endpoint
ab -n 1000 -c 10 \
  -H "Authorization: Bearer {token}" \
  "http://localhost:8000/api/{user_id}/tasks/search?q=test"

# Expected: <1s average response time
```

### Load Test: WebSocket Connections

```bash
# Install websocket-bench
npm install -g websocket-bench

# Test concurrent connections
websocket-bench ws://localhost:8000/socket.io/ \
  -a 1000 -c 100

# Expected: 1000 connections established, <2s connection time
```

## Next Steps

1. ✅ Environment setup complete
2. ✅ Database migrations applied
3. ✅ All features tested manually
4. ⏭️ Run `/sp.tasks` to generate implementation tasks
5. ⏭️ Begin Phase A implementation (Due Dates & Reminders)

## Additional Resources

- **API Documentation**: http://localhost:8000/docs (Swagger UI)
- **Database Schema**: See [data-model.md](./data-model.md)
- **API Contracts**: See [contracts/](./contracts/) directory
- **Technology Decisions**: See [research.md](./research.md)

---

**Quickstart Status**: ✅ Complete  
**Ready for Implementation**: Yes  
**Next Command**: `/sp.tasks` to generate implementation tasks
