---
name: backend-core
description: Generate backend routes, handle HTTP requests/responses, and connect to databases. Use for API and server-side development.
---

# Backend Core Development

## Instructions

1. **Routing Structure**
   - Create RESTful routes (GET, POST, PUT, DELETE)
   - Use clear route naming conventions
   - Separate routes into modular files

2. **Request & Response Handling**
   - Parse request body and params properly
   - Validate incoming data
   - Send structured JSON responses
   - Handle status codes correctly (200, 201, 400, 404, 500)

3. **Database Connection**
   - Establish secure DB connection
   - Use environment variables for credentials
   - Implement CRUD operations
   - Handle DB errors gracefully

4. **Error Handling**
   - Use centralized error middleware
   - Return consistent error messages
   - Prevent sensitive data exposure

## Best Practices
- Follow MVC architecture
- Keep controllers clean and reusable
- Use async/await for async operations
- Sanitize and validate inputs
- Use proper HTTP status codes
- Close unused DB connections