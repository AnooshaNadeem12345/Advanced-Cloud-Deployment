"""
Unit tests for Task Service.

Tests the TaskService class methods in isolation,
using mocked repositories to verify business logic.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from src.services.task_service import (
    TaskService,
    TaskNotFoundError,
    TaskValidationError,
)
from src.models.task import Task, TaskCreate, TaskUpdate
from src.repositories.task_repository import TaskRepository


@pytest.fixture
def mock_session() -> AsyncMock:
    """Create a mocked async database session."""
    return AsyncMock(spec=AsyncSession)


@pytest.fixture
def mock_repository() -> AsyncMock:
    """Create a mocked TaskRepository."""
    repo = AsyncMock(spec=TaskRepository)
    repo.create = AsyncMock()
    repo.get_by_user = AsyncMock()
    repo.get_by_id = AsyncMock()
    repo.update = AsyncMock()
    repo.delete = AsyncMock()
    repo.toggle_completion = AsyncMock()
    return repo


@pytest.fixture
def service(mock_session: AsyncSession, mock_repository: AsyncMock) -> TaskService:
    """Create a TaskService with mocked dependencies."""
    with patch.object(TaskService, '__init__', lambda x, session: None):
        svc = TaskService.__new__(TaskService)
        svc.repository = mock_repository
        return svc


@pytest.fixture
def sample_task_data() -> TaskCreate:
    """Create sample task creation data."""
    return TaskCreate(
        title="Test Task",
        description="Test description for unit testing",
    )


@pytest.fixture
def sample_task(sample_task_data: TaskCreate) -> Task:
    """Create a sample Task instance."""
    user_id = uuid4()
    return Task(
        id=uuid4(),
        user_id=user_id,
        title=sample_task_data.title,
        description=sample_task_data.description,
        completed=False,
    )


class TestTaskServiceValidation:
    """Test TaskService validation methods."""

    def test_validate_title_valid(self, service: TaskService) -> None:
        """Test validation of valid title."""
        # Should not raise
        service._validate_title("Valid Title")
        service._validate_title("A")  # Minimum length
        service._validate_title("A" * 200)  # Maximum length

    def test_validate_title_empty_raises(self, service: TaskService) -> None:
        """Test that empty title raises validation error."""
        with pytest.raises(TaskValidationError) as exc_info:
            service._validate_title("")
        
        assert "empty" in str(exc_info.value.message).lower()
        assert exc_info.value.field == "title"

    def test_validate_title_whitespace_raises(self, service: TaskService) -> None:
        """Test that whitespace-only title raises validation error."""
        with pytest.raises(TaskValidationError) as exc_info:
            service._validate_title("   ")
        
        assert "empty" in str(exc_info.value.message).lower()
        assert exc_info.value.field == "title"

    def test_validate_title_too_long_raises(self, service: TaskService) -> None:
        """Test that too-long title raises validation error."""
        long_title = "A" * 201
        
        with pytest.raises(TaskValidationError) as exc_info:
            service._validate_title(long_title)
        
        assert "200" in str(exc_info.value.message)
        assert exc_info.value.field == "title"

    def test_validate_description_valid(self, service: TaskService) -> None:
        """Test validation of valid description."""
        # Should not raise
        service._validate_description(None)
        service._validate_description("")
        service._validate_description("Valid description")
        service._validate_description("A" * 2000)  # Maximum length

    def test_validate_description_too_long_raises(self, service: TaskService) -> None:
        """Test that too-long description raises validation error."""
        long_desc = "A" * 2001
        
        with pytest.raises(TaskValidationError) as exc_info:
            service._validate_description(long_desc)
        
        assert "2000" in str(exc_info.value.message)
        assert exc_info.value.field == "description"


class TestTaskServiceCreateTask:
    """Test TaskService.create_task method."""

    @pytest.mark.asyncio
    async def test_create_task_success(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
        sample_task_data: TaskCreate,
    ) -> None:
        """Test successful task creation."""
        user_id = uuid4()
        created_task = Task(
            id=uuid4(),
            user_id=user_id,
            title=sample_task_data.title,
            description=sample_task_data.description,
            completed=False,
        )
        mock_repository.create = AsyncMock(return_value=created_task)

        result = await service.create_task(sample_task_data, user_id)

        assert result.title == sample_task_data.title
        assert result.description == sample_task_data.description
        assert result.completed is False
        mock_repository.create.assert_called_once_with(sample_task_data, user_id)

    @pytest.mark.asyncio
    async def test_create_task_with_empty_title_raises(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test that empty title raises validation error."""
        user_id = uuid4()
        # Use model_construct to bypass Pydantic validation and test service validation
        task_data = TaskCreate.model_construct(title="", description="Test")

        with pytest.raises(TaskValidationError) as exc_info:
            await service.create_task(task_data, user_id)
        
        assert "empty" in str(exc_info.value.message).lower()
        mock_repository.create.assert_not_called()

    @pytest.mark.asyncio
    async def test_create_task_with_whitespace_title_raises(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test that whitespace-only title raises validation error."""
        user_id = uuid4()
        task_data = TaskCreate.model_construct(title="   ", description="Test")

        with pytest.raises(TaskValidationError) as exc_info:
            await service.create_task(task_data, user_id)
        
        assert "empty" in str(exc_info.value.message).lower()
        mock_repository.create.assert_not_called()

    @pytest.mark.asyncio
    async def test_create_task_with_long_title_raises(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test that too-long title raises validation error."""
        user_id = uuid4()
        task_data = TaskCreate.model_construct(title="A" * 201, description="Test")

        with pytest.raises(TaskValidationError) as exc_info:
            await service.create_task(task_data, user_id)
        
        assert "200" in str(exc_info.value.message)
        mock_repository.create.assert_not_called()

    @pytest.mark.asyncio
    async def test_create_task_with_long_description_raises(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test that too-long description raises validation error."""
        user_id = uuid4()
        task_data = TaskCreate.model_construct(
            title="Valid Title",
            description="A" * 2001,
        )

        with pytest.raises(TaskValidationError) as exc_info:
            await service.create_task(task_data, user_id)
        
        assert "2000" in str(exc_info.value.message)
        mock_repository.create.assert_not_called()

    @pytest.mark.asyncio
    async def test_create_task_minimal(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test task creation with minimal data."""
        user_id = uuid4()
        task_data = TaskCreate(title="Minimal Task")
        
        created_task = Task(
            id=uuid4(),
            user_id=user_id,
            title="Minimal Task",
            description=None,
            completed=False,
        )
        mock_repository.create = AsyncMock(return_value=created_task)

        result = await service.create_task(task_data, user_id)

        assert result.title == "Minimal Task"
        assert result.description is None


class TestTaskServiceGetTasks:
    """Test TaskService.get_tasks method."""

    @pytest.mark.asyncio
    async def test_get_tasks_success(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test successful retrieval of all tasks."""
        user_id = uuid4()
        mock_tasks = [
            Task(
                id=uuid4(),
                user_id=user_id,
                title=f"Task {i}",
                description=f"Desc {i}",
                completed=False,
            )
            for i in range(3)
        ]
        mock_repository.get_by_user = AsyncMock(return_value=mock_tasks)

        result = await service.get_tasks(user_id)

        assert len(result) == 3
        assert all(isinstance(task, Task) for task in result)
        mock_repository.get_by_user.assert_called_once_with(user_id)

    @pytest.mark.asyncio
    async def test_get_tasks_empty(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test retrieval when user has no tasks."""
        user_id = uuid4()
        mock_repository.get_by_user = AsyncMock(return_value=[])

        result = await service.get_tasks(user_id)

        assert result == []
        mock_repository.get_by_user.assert_called_once_with(user_id)


class TestTaskServiceGetTask:
    """Test TaskService.get_task method."""

    @pytest.mark.asyncio
    async def test_get_task_success(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test successful retrieval of a specific task."""
        task_id = uuid4()
        user_id = uuid4()
        mock_task = Task(
            id=task_id,
            user_id=user_id,
            title="Test Task",
            description="Test",
            completed=False,
        )
        mock_repository.get_by_id = AsyncMock(return_value=mock_task)

        result = await service.get_task(task_id, user_id)

        assert result.id == task_id
        assert result.user_id == user_id
        mock_repository.get_by_id.assert_called_once_with(task_id, user_id)

    @pytest.mark.asyncio
    async def test_get_task_not_found_raises(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test that non-existent task raises error."""
        task_id = uuid4()
        user_id = uuid4()
        mock_repository.get_by_id = AsyncMock(return_value=None)

        with pytest.raises(TaskNotFoundError) as exc_info:
            await service.get_task(task_id, user_id)
        
        assert str(task_id) in str(exc_info.value)


class TestTaskServiceUpdateTask:
    """Test TaskService.update_task method."""

    @pytest.mark.asyncio
    async def test_update_task_success(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test successful task update."""
        task_id = uuid4()
        user_id = uuid4()
        update_data = TaskUpdate(
            title="Updated Title",
            description="Updated description",
        )
        updated_task = Task(
            id=task_id,
            user_id=user_id,
            title=update_data.title,
            description=update_data.description,
            completed=False,
        )
        mock_repository.update = AsyncMock(return_value=updated_task)

        result = await service.update_task(task_id, user_id, update_data)

        assert result.title == "Updated Title"
        mock_repository.update.assert_called_once_with(task_id, user_id, update_data)

    @pytest.mark.asyncio
    async def test_update_task_with_invalid_title_raises(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test that invalid title in update raises error."""
        task_id = uuid4()
        user_id = uuid4()
        # Use model_construct to bypass Pydantic validation and test service validation
        update_data = TaskUpdate.model_construct(title="")

        with pytest.raises(TaskValidationError) as exc_info:
            await service.update_task(task_id, user_id, update_data)
        
        assert "empty" in str(exc_info.value.message).lower()
        mock_repository.update.assert_not_called()

    @pytest.mark.asyncio
    async def test_update_task_partial(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test partial update (only title)."""
        task_id = uuid4()
        user_id = uuid4()
        update_data = TaskUpdate(title="New Title Only")
        
        updated_task = Task(
            id=task_id,
            user_id=user_id,
            title="New Title Only",
            description="Original description",
            completed=False,
        )
        mock_repository.update = AsyncMock(return_value=updated_task)

        result = await service.update_task(task_id, user_id, update_data)

        assert result.title == "New Title Only"

    @pytest.mark.asyncio
    async def test_update_task_not_found_raises(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test that updating non-existent task raises error."""
        task_id = uuid4()
        user_id = uuid4()
        update_data = TaskUpdate(title="New Title")
        mock_repository.update = AsyncMock(return_value=None)

        with pytest.raises(TaskNotFoundError) as exc_info:
            await service.update_task(task_id, user_id, update_data)
        
        assert str(task_id) in str(exc_info.value)


class TestTaskServiceDeleteTask:
    """Test TaskService.delete_task method."""

    @pytest.mark.asyncio
    async def test_delete_task_success(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test successful task deletion."""
        task_id = uuid4()
        user_id = uuid4()
        mock_repository.delete = AsyncMock(return_value=True)

        # Should not raise
        await service.delete_task(task_id, user_id)

        mock_repository.delete.assert_called_once_with(task_id, user_id)

    @pytest.mark.asyncio
    async def test_delete_task_not_found_raises(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test that deleting non-existent task raises error."""
        task_id = uuid4()
        user_id = uuid4()
        mock_repository.delete = AsyncMock(return_value=False)

        with pytest.raises(TaskNotFoundError) as exc_info:
            await service.delete_task(task_id, user_id)
        
        assert str(task_id) in str(exc_info.value)


class TestTaskServiceToggleCompletion:
    """Test TaskService.toggle_task_completion method."""

    @pytest.mark.asyncio
    async def test_toggle_completion_success(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test successful completion toggle."""
        task_id = uuid4()
        user_id = uuid4()
        toggled_task = Task(
            id=task_id,
            user_id=user_id,
            title="Test",
            description="Test",
            completed=True,
        )
        mock_repository.toggle_completion = AsyncMock(return_value=toggled_task)

        result = await service.toggle_task_completion(task_id, user_id)

        assert result.completed is True
        mock_repository.toggle_completion.assert_called_once_with(task_id, user_id)

    @pytest.mark.asyncio
    async def test_toggle_completion_not_found_raises(
        self,
        service: TaskService,
        mock_repository: AsyncMock,
    ) -> None:
        """Test that toggling non-existent task raises error."""
        task_id = uuid4()
        user_id = uuid4()
        mock_repository.toggle_completion = AsyncMock(return_value=None)

        with pytest.raises(TaskNotFoundError) as exc_info:
            await service.toggle_task_completion(task_id, user_id)
        
        assert str(task_id) in str(exc_info.value)


class TestTaskServiceConstants:
    """Test TaskService validation constants."""

    def test_title_max_length_constant(self) -> None:
        """Test TITLE_MAX_LENGTH constant."""
        assert TaskService.TITLE_MAX_LENGTH == 200

    def test_title_min_length_constant(self) -> None:
        """Test TITLE_MIN_LENGTH constant."""
        assert TaskService.TITLE_MIN_LENGTH == 1

    def test_description_max_length_constant(self) -> None:
        """Test DESCRIPTION_MAX_LENGTH constant."""
        assert TaskService.DESCRIPTION_MAX_LENGTH == 2000
