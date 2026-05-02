# Quickstart: AI Chatbot Layer (Spec 4)

**Feature**: 004-ai-chatbot
**Date**: 2026-04-07

## Prerequisites

- Python 3.12+ with `pip`
- Node.js 20+ (for frontend)
- Neon Serverless PostgreSQL database (reuse from Specs 1–3)
- OpenAI API key with access to `gpt-4o`
- Existing backend running from Specs 1–3 (do not modify)
- Existing frontend running from Specs 1–3 (do not modify)

## Backend Setup

### 1. Install new dependencies

```bash
cd backend
pip install openai-agents mcp
```

Add to `requirements.txt`:
```
openai-agents>=0.0.3
mcp>=1.0.0
```

### 2. Configure environment variables

Add to `backend/.env`:

```env
# OpenAI Configuration
OPENAI_API_KEY=sk-your-openai-api-key-here
MCP_SERVER_URL=http://localhost:8000
```

Update `backend/src/core/config.py`:

```python
# AI / Agent Configuration
openai_api_key: str
mcp_server_url: str = "http://localhost:8000"
```

### 3. Run database migration

```bash
cd backend
alembic upgrade head
```

This creates the `conversations` and `messages` tables.

> **Note**: If the migration file doesn't exist yet, it will be created during implementation as `alembic/versions/002_create_conversations_and_messages_tables.py`.

### 4. Start the backend

```bash
cd backend
uvicorn src.main:app --reload --port 8000
```

Verify the chat endpoint is registered:

```bash
curl http://localhost:8000/docs
# Look for POST /api/{user_id}/chat under the "chat" tag
```

## Frontend Setup

### 1. Install ChatKit

```bash
cd frontend
npm install @openai/chatkit
```

### 2. Add chat page

Create `frontend/src/app/chat/page.tsx` per the implementation plan.

### 3. Add navigation link

Add a "Chat" link to the existing navigation in the frontend app.

### 4. Start the frontend

```bash
cd frontend
npm run dev
```

Visit `http://localhost:3000/chat` to access the chat interface.

## Testing the Chat Endpoint (Without Frontend)

```bash
# Get a valid JWT token from your auth endpoint first
TOKEN="your-jwt-token"
USER_ID="your-user-uuid"

# Start a new conversation
curl -X POST http://localhost:8000/api/$USER_ID/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Add a task to buy groceries"}'

# Continue the conversation (use conversation_id from previous response)
curl -X POST http://localhost:8000/api/$USER_ID/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "conversation_id": "uuid-from-previous-response",
    "message": "Show my tasks"
  }'
```

## Running Tests

```bash
cd backend
pytest tests/test_chat_endpoint.py -v
pytest tests/test_mcp_tools.py -v
pytest tests/test_agent_runner.py -v
```

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `401 Unauthorized` | Missing or invalid JWT | Ensure `Authorization: Bearer <token>` header is set |
| `403 Forbidden` | user_id mismatch | The UUID in URL must match the `user_id` claim in your JWT |
| `500 Internal Error` | OpenAI API key invalid or MCP server down | Check `OPENAI_API_KEY` in `.env`; verify MCP tools are registered |
| Empty response | Agent returned no tool calls | Check agent prompt and intent mapping in `agent/prompts.py` |
| Conversation not persisting | DB tables not created | Run `alembic upgrade head` |
