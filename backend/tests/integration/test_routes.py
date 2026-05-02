"""
Integration tests for Task API routes.

Tests the complete API flow including authentication, authorization,
and task CRUD operations with completion toggle.
"""

import asyncio
import pytest
from datetime import datetime, timedelta, timezone
from typing import AsyncGenerator
from uuid import uuid4

import jwt
import pytest_asyncio
from fastapi import FastAPI
from httpx import AsyncClient, ASGITransport

from src.main import create_application
from src.core.database import init_db, close_db, engine
from src.core.config import get_settings
from sqlmodel import SQLModel


# Test fixtures
@pytest_asyncio.fixture(scope="function")
async def app() -> AsyncGenerator[FastAPI, None]:
    """
    Create and configure the test application.

    Yields:
        FastAPI: Test application instance.
    """
    test_app = create_application()
    
    # Initialize database tables for testing
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    
    yield test_app
    
    # Cleanup: Drop tables after test
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    """
    Create an async test client.

    Yields:
        AsyncClient: HTTPX async client for testing.
    """
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


@pytest.fixture
def test_user_id() -> str:
    """Generate a test user ID."""
    return str(uuid4())


@pytest.fixture
def test_user_id_2() -> str:
    """Generate a second test user ID for isolation tests."""
    return str(uuid4())


@pytest.fixture
def valid_token(test_user_id: str) -> str:
    """
    Generate a valid JWT token for a test user.

    Args:
        test_user_id: UUID string of the test user.

    Returns:
        str: Valid JWT token.
    """
    settings = get_settings()
    payload = {
        "user_id": test_user_id,
        "sub": test_user_id,
        "exp": datetime.now(timezone.utc) + timedelta(days=1),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, settings.better_auth_secret, algorithm=settings.jwt_algorithm)


@pytest.fixture
def expired_token(test_user_id: str) -> str:
    """
    Generate an expired JWT token.

    Args:
        test_user_id: UUID string of the test user.

    Returns:
        str: Expired JWT token.
    """
    settings = get_settings()
    payload = {
        "user_id": test_user_id,
        "sub": test_user_id,
        "exp": datetime.now(timezone.utc) - timedelta(hours=1),
        "iat": datetime.now(timezone.utc) - timedelta(hours=2),
    }
    return jwt.encode(payload, settings.better_auth_secret, algorithm=settings.jwt_algorithm)


@pytest.fixture
def invalid_token() -> str:
    """Generate an invalid JWT token with wrong signature."""
    return "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoidGVzdCJ9.invalid_signature"


@pytest.fixture
def task_data() -> dict:
    """Generate valid task creation data."""
    return {
        "title": "Test Task",
        "description": "Test description for integration testing",
    }


@pytest.fixture
def task_data_minimal() -> dict:
    """Generate minimal valid task creation data."""
    return {
        "title": "Minimal Task",
    }


# =============================================================================
# Authentication & Authorization Tests (Phase 5 - Security)
# =============================================================================

class TestAuthentication:
    """Test JWT authentication on protected endpoints."""

    @pytest.mark.asyncio
    async def test_missing_token_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str,
    ) -> None:
        """Test that missing token returns 401 Unauthorized."""
        response = await client.get(f"/api/{test_user_id}/tasks")
        
        assert response.status_code == 401
        data = response.json()
        assert data["success"] is False
        assert "Missing authentication token" in data["detail"]["error"]["message"]

    @pytest.mark.asyncio
    async def test_invalid_token_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str,
        invalid_token: str,
    ) -> None:
        """Test that invalid token returns 401 Unauthorized."""
        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {invalid_token}"},
        )
        
        assert response.status_code == 401
        data = response.json()
        assert data["success"] is False
        assert "Invalid authentication token" in data["detail"]["error"]["message"]

    @pytest.mark.asyncio
    async def test_expired_token_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str,
        expired_token: str,
    ) -> None:
        """Test that expired token returns 401 Unauthorized."""
        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {expired_token}"},
        )
        
        assert response.status_code == 401
        data = response.json()
        assert data["success"] is False
        assert "Token has expired" in data["detail"]["error"]["message"]


class TestUserIsolation:
    """Test user isolation and authorization (403 Forbidden)."""

    @pytest.mark.asyncio
    async def test_user_id_mismatch_returns_403(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_id_2: str,
        valid_token: str,
    ) -> None:
        """Test that user_id mismatch returns 403 Forbidden."""
        # Token belongs to test_user_id, but URL uses test_user_id_2
        response = await client.get(
            f"/api/{test_user_id_2}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
        )
        
        assert response.status_code == 403
        data = response.json()
        assert data["success"] is False
        assert "Access denied" in data["detail"]["error"]["message"]
        assert "another user" in data["detail"]["error"]["message"]

    @pytest.mark.asyncio
    async def test_user_cannot_access_other_user_task(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_id_2: str,
        valid_token: str,
        task_data: dict,
    ) -> None:
        """Test that user cannot access another user's task by ID."""
        # First, create a task as test_user_id
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        assert create_response.status_code == 201
        created_task = create_response.json()["data"]
        task_id = created_task["id"]
        
        # Try to access the task with a token from a different user
        token_for_user_2 = jwt.encode(
            {
                "user_id": test_user_id_2,
                "sub": test_user_id_2,
                "exp": datetime.now(timezone.utc) + timedelta(days=1),
            },
            get_settings().better_auth_secret,
            algorithm=get_settings().jwt_algorithm,
        )
        
        get_response = await client.get(
            f"/api/{test_user_id_2}/tasks/{task_id}",
            headers={"Authorization": f"Bearer {token_for_user_2}"},
        )
        
        # Should return 403 because user_id in URL doesn't match token
        assert get_response.status_code == 403

    @pytest.mark.asyncio
    async def test_user_cannot_update_other_user_task(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_id_2: str,
        valid_token: str,
        task_data: dict,
    ) -> None:
        """Test that user cannot update another user's task."""
        # Create a task as test_user_id
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        assert create_response.status_code == 201
        created_task = create_response.json()["data"]
        task_id = created_task["id"]
        
        # Try to update with different user's token
        token_for_user_2 = jwt.encode(
            {
                "user_id": test_user_id_2,
                "sub": test_user_id_2,
                "exp": datetime.now(timezone.utc) + timedelta(days=1),
            },
            get_settings().better_auth_secret,
            algorithm=get_settings().jwt_algorithm,
        )
        
        update_response = await client.put(
            f"/api/{test_user_id_2}/tasks/{task_id}",
            headers={"Authorization": f"Bearer {token_for_user_2}"},
            json={"title": "Hacked Title"},
        )
        
        assert update_response.status_code == 403

    @pytest.mark.asyncio
    async def test_user_cannot_delete_other_user_task(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_id_2: str,
        valid_token: str,
        task_data: dict,
    ) -> None:
        """Test that user cannot delete another user's task."""
        # Create a task as test_user_id
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        assert create_response.status_code == 201
        created_task = create_response.json()["data"]
        task_id = created_task["id"]
        
        # Try to delete with different user's token
        token_for_user_2 = jwt.encode(
            {
                "user_id": test_user_id_2,
                "sub": test_user_id_2,
                "exp": datetime.now(timezone.utc) + timedelta(days=1),
            },
            get_settings().better_auth_secret,
            algorithm=get_settings().jwt_algorithm,
        )
        
        delete_response = await client.delete(
            f"/api/{test_user_id_2}/tasks/{task_id}",
            headers={"Authorization": f"Bearer {token_for_user_2}"},
        )
        
        assert delete_response.status_code == 403

    @pytest.mark.asyncio
    async def test_user_cannot_toggle_other_user_task_completion(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_id_2: str,
        valid_token: str,
        task_data: dict,
    ) -> None:
        """Test that user cannot toggle completion of another user's task."""
        # Create a task as test_user_id
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        assert create_response.status_code == 201
        created_task = create_response.json()["data"]
        task_id = created_task["id"]
        
        # Try to toggle with different user's token
        token_for_user_2 = jwt.encode(
            {
                "user_id": test_user_id_2,
                "sub": test_user_id_2,
                "exp": datetime.now(timezone.utc) + timedelta(days=1),
            },
            get_settings().better_auth_secret,
            algorithm=get_settings().jwt_algorithm,
        )
        
        toggle_response = await client.patch(
            f"/api/{test_user_id_2}/tasks/{task_id}/complete",
            headers={"Authorization": f"Bearer {token_for_user_2}"},
        )
        
        assert toggle_response.status_code == 403


# =============================================================================
# Task CRUD Tests (Phase 3 - User Story 1)
# =============================================================================

class TestTaskCreation:
    """Test task creation endpoint."""

    @pytest.mark.asyncio
    async def test_create_task_success(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
        task_data: dict,
    ) -> None:
        """Test successful task creation."""
        response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        
        assert response.status_code == 201
        data = response.json()
        
        assert data["success"] is True
        assert data["data"] is not None
        assert data["error"] is None
        assert data["data"]["title"] == task_data["title"]
        assert data["data"]["description"] == task_data["description"]
        assert data["data"]["completed"] is False
        assert data["data"]["user_id"] == test_user_id
        assert "id" in data["data"]
        assert "created_at" in data["data"]
        assert "updated_at" in data["data"]

    @pytest.mark.asyncio
    async def test_create_task_minimal(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
        task_data_minimal: dict,
    ) -> None:
        """Test task creation with minimal data."""
        response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data_minimal,
        )
        
        assert response.status_code == 201
        data = response.json()
        
        assert data["data"]["title"] == task_data_minimal["title"]
        assert data["data"]["description"] is None

    @pytest.mark.asyncio
    async def test_create_task_empty_title_returns_400(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
    ) -> None:
        """Test that empty title returns 400 Bad Request."""
        response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json={"title": "", "description": "Test"},
        )
        
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_create_task_whitespace_title_returns_400(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
    ) -> None:
        """Test that whitespace-only title returns 400 Bad Request."""
        response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json={"title": "   ", "description": "Test"},
        )
        
        assert response.status_code == 400


class TestTaskRetrieval:
    """Test task retrieval endpoints."""

    @pytest.mark.asyncio
    async def test_get_tasks_empty(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
    ) -> None:
        """Test getting tasks when user has no tasks."""
        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        assert data["data"] == []

    @pytest.mark.asyncio
    async def test_get_tasks_with_data(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
        task_data: dict,
    ) -> None:
        """Test getting tasks when user has tasks."""
        # Create a task first
        await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        
        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        assert len(data["data"]) == 1
        assert data["data"][0]["title"] == task_data["title"]

    @pytest.mark.asyncio
    async def test_get_task_by_id(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
        task_data: dict,
    ) -> None:
        """Test getting a specific task by ID."""
        # Create a task first
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        task_id = create_response.json()["data"]["id"]
        
        response = await client.get(
            f"/api/{test_user_id}/tasks/{task_id}",
            headers={"Authorization": f"Bearer {valid_token}"},
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["data"]["id"] == task_id
        assert data["data"]["title"] == task_data["title"]

    @pytest.mark.asyncio
    async def test_get_nonexistent_task_returns_404(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
    ) -> None:
        """Test getting a non-existent task returns 404."""
        fake_id = str(uuid4())
        
        response = await client.get(
            f"/api/{test_user_id}/tasks/{fake_id}",
            headers={"Authorization": f"Bearer {valid_token}"},
        )
        
        assert response.status_code == 404


class TestTaskUpdate:
    """Test task update endpoint."""

    @pytest.mark.asyncio
    async def test_update_task_success(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
        task_data: dict,
    ) -> None:
        """Test successful task update."""
        # Create a task first
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        task_id = create_response.json()["data"]["id"]
        
        # Update the task
        update_data = {
            "title": "Updated Title",
            "description": "Updated description",
        }
        response = await client.put(
            f"/api/{test_user_id}/tasks/{task_id}",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=update_data,
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["data"]["title"] == update_data["title"]
        assert data["data"]["description"] == update_data["description"]

    @pytest.mark.asyncio
    async def test_update_task_partial(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
        task_data: dict,
    ) -> None:
        """Test partial task update (only title)."""
        # Create a task first
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        task_id = create_response.json()["data"]["id"]
        
        # Update only the title
        response = await client.put(
            f"/api/{test_user_id}/tasks/{task_id}",
            headers={"Authorization": f"Bearer {valid_token}"},
            json={"title": "New Title Only"},
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["data"]["title"] == "New Title Only"
        assert data["data"]["description"] == task_data["description"]

    @pytest.mark.asyncio
    async def test_update_nonexistent_task_returns_404(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
    ) -> None:
        """Test updating a non-existent task returns 404."""
        fake_id = str(uuid4())
        
        response = await client.put(
            f"/api/{test_user_id}/tasks/{fake_id}",
            headers={"Authorization": f"Bearer {valid_token}"},
            json={"title": "Update"},
        )
        
        assert response.status_code == 404


class TestTaskDelete:
    """Test task delete endpoint."""

    @pytest.mark.asyncio
    async def test_delete_task_success(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
        task_data: dict,
    ) -> None:
        """Test successful task deletion."""
        # Create a task first
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        task_id = create_response.json()["data"]["id"]
        
        # Delete the task
        response = await client.delete(
            f"/api/{test_user_id}/tasks/{task_id}",
            headers={"Authorization": f"Bearer {valid_token}"},
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        assert data["data"] is None
        
        # Verify task is deleted
        get_response = await client.get(
            f"/api/{test_user_id}/tasks/{task_id}",
            headers={"Authorization": f"Bearer {valid_token}"},
        )
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_nonexistent_task_returns_404(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
    ) -> None:
        """Test deleting a non-existent task returns 404."""
        fake_id = str(uuid4())
        
        response = await client.delete(
            f"/api/{test_user_id}/tasks/{fake_id}",
            headers={"Authorization": f"Bearer {valid_token}"},
        )
        
        assert response.status_code == 404


# =============================================================================
# Task Completion Toggle Tests (Phase 4 - User Story 2)
# =============================================================================

class TestTaskCompletionToggle:
    """Test task completion toggle endpoint (PATCH /complete)."""

    @pytest.mark.asyncio
    async def test_toggle_task_completion_false_to_true(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
        task_data: dict,
    ) -> None:
        """Test toggling task completion from False to True."""
        # Create a task (completed=False by default)
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        task_id = create_response.json()["data"]["id"]
        assert create_response.json()["data"]["completed"] is False
        
        # Toggle completion
        response = await client.patch(
            f"/api/{test_user_id}/tasks/{task_id}/complete",
            headers={"Authorization": f"Bearer {valid_token}"},
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        assert data["data"]["completed"] is True
        assert data["data"]["id"] == task_id

    @pytest.mark.asyncio
    async def test_toggle_task_completion_true_to_false(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
        task_data: dict,
    ) -> None:
        """Test toggling task completion from True to False."""
        # Create a task and complete it first
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        task_id = create_response.json()["data"]["id"]
        
        # Complete the task
        await client.patch(
            f"/api/{test_user_id}/tasks/{task_id}/complete",
            headers={"Authorization": f"Bearer {valid_token}"},
        )
        
        # Toggle back to incomplete
        response = await client.patch(
            f"/api/{test_user_id}/tasks/{task_id}/complete",
            headers={"Authorization": f"Bearer {valid_token}"},
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["data"]["completed"] is False

    @pytest.mark.asyncio
    async def test_toggle_multiple_times(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
        task_data: dict,
    ) -> None:
        """Test toggling completion multiple times."""
        # Create a task
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        task_id = create_response.json()["data"]["id"]
        
        # Toggle 5 times
        for i in range(5):
            response = await client.patch(
                f"/api/{test_user_id}/tasks/{task_id}/complete",
                headers={"Authorization": f"Bearer {valid_token}"},
            )
            assert response.status_code == 200
            expected = (i + 1) % 2  # Alternates between 1 and 0
            assert response.json()["data"]["completed"] == bool(expected)

    @pytest.mark.asyncio
    async def test_toggle_nonexistent_task_returns_404(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
    ) -> None:
        """Test toggling completion of non-existent task returns 404."""
        fake_id = str(uuid4())
        
        response = await client.patch(
            f"/api/{test_user_id}/tasks/{fake_id}/complete",
            headers={"Authorization": f"Bearer {valid_token}"},
        )
        
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_toggle_preserves_other_fields(
        self,
        client: AsyncClient,
        test_user_id: str,
        valid_token: str,
        task_data: dict,
    ) -> None:
        """Test that toggling preserves title and description."""
        # Create a task
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        task_id = create_response.json()["data"]["id"]
        
        # Toggle completion
        response = await client.patch(
            f"/api/{test_user_id}/tasks/{task_id}/complete",
            headers={"Authorization": f"Bearer {valid_token}"},
        )
        
        data = response.json()["data"]
        assert data["title"] == task_data["title"]
        assert data["description"] == task_data["description"]
        assert data["completed"] is True

    @pytest.mark.asyncio
    async def test_toggle_with_invalid_token_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str,
        invalid_token: str,
        task_data: dict,
        valid_token: str,
    ) -> None:
        """Test that toggling with invalid token returns 401."""
        # Create a task first
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        task_id = create_response.json()["data"]["id"]
        
        # Try to toggle with invalid token
        response = await client.patch(
            f"/api/{test_user_id}/tasks/{task_id}/complete",
            headers={"Authorization": f"Bearer {invalid_token}"},
        )
        
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_toggle_with_expired_token_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str,
        expired_token: str,
        task_data: dict,
        valid_token: str,
    ) -> None:
        """Test that toggling with expired token returns 401."""
        # Create a task first
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            headers={"Authorization": f"Bearer {valid_token}"},
            json=task_data,
        )
        task_id = create_response.json()["data"]["id"]
        
        # Try to toggle with expired token
        response = await client.patch(
            f"/api/{test_user_id}/tasks/{task_id}/complete",
            headers={"Authorization": f"Bearer {expired_token}"},
        )
        
        assert response.status_code == 401
