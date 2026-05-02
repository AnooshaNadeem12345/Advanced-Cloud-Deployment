# Docker Compose Quick Reference

## Start Everything
```bash
# First time setup
cp .env.example .env
# Edit .env with your configuration

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f
```

## Access Points
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

## Common Commands
```bash
# Stop services
docker-compose down

# Restart a service
docker-compose restart backend

# View logs
docker-compose logs -f backend

# Run migrations
docker-compose exec backend alembic upgrade head

# Access backend shell
docker-compose exec backend bash

# Access Redis CLI
docker-compose exec redis redis-cli

# Rebuild after code changes
docker-compose up -d --build
```

## Troubleshooting
```bash
# Check service status
docker-compose ps

# View all logs
docker-compose logs

# Restart everything
docker-compose restart

# Nuclear option (removes all data)
docker-compose down -v
docker-compose up -d --build
```

See DOCKER_SETUP.md for detailed documentation.
