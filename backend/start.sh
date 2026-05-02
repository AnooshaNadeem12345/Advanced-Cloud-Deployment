#!/bin/sh

echo "Starting backend server..."

# Try to run migrations, but don't fail if they don't work
echo "Running database migrations..."
alembic upgrade head 2>&1 || {
    echo "Warning: Database migrations failed or skipped."
    echo "Reason: Invalid or missing database configuration."
    echo "The server will start without running migrations."
    echo "To run migrations later, set DATABASE_URL in .env and run: alembic upgrade head"
}

echo "Starting FastAPI server on port 8000..."
exec uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4
