---
name: data-skill-database-design
description: Create structured database tables, schema designs, and migrations. Use for backend data modeling and system architecture.
---

# DataSkill – Tables, Schema & Migrations

## Instructions

1. **Schema Planning**
   - Identify core entities
   - Define relationships (1-1, 1-M, M-M)
   - Normalize data (avoid redundancy)
   - Choose proper data types

2. **Table Creation**
   - Define primary keys
   - Add foreign keys with constraints
   - Set NOT NULL where required
   - Add default values when appropriate
   - Use indexes for performance-critical fields

3. **Relationships**
   - Use foreign key constraints
   - Implement junction tables for many-to-many
   - Apply cascading rules carefully (ON DELETE / ON UPDATE)

4. **Migrations**
   - Version control schema changes
   - Write up/down migration logic
   - Avoid destructive changes in production
   - Test migrations before deployment

## Best Practices
- Use UUID or auto-increment IDs consistently
- Keep table names plural (e.g., users, orders)
- Avoid storing computed data unless necessary
- Add timestamps (created_at, updated_at)
- Think about scalability from day one