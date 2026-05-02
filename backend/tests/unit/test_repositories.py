"""
Unit tests for Task Repository.

Tests the TaskRepository class methods in isolation,
using mocked database sessions to verify database operations.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete

from src.repositories.task_repository import TaskRepository
from src.models.task import Task, TaskCreate, TaskUpdate


@pytest.fixture
def mock_session() -> AsyncMock:
    """Create a mocked async database session."""
    session = AsyncMock(spec=AsyncSession)
    session.flush = AsyncMock()
    session.refresh = AsyncMock()
    session.execute = AsyncMock()
    session.add = MagicMock()
    return session


@pytest.fixture
def repository(mock_session: AsyncMock) -> TaskRepository:
    """Create a TaskRepository with mocked session."""
    return TaskRepository(mock_session)


@pytest.fixture
def sample_task_data() -> TaskCreate:
    """Create sample task creation data."""
    return TaskCreate(
        title="Test Task",
        description="Test description",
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


class TestTaskRepositoryCreate:
    """Test TaskRepository.create method."""

    @pytest.mark.asyncio
    async def test_create_task_success(
        self,
        repository: TaskRepository,
        sample_task_data: TaskCreate,
        mock_session: AsyncMock,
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

        # Mock the flush and refresh to simulate DB assignment
        mock_session.flush = AsyncMock()
        mock_session.refresh = AsyncMock(side_effect=lambda x: None)

        task = await repository.create(sample_task_data, user_id)

        # Verify session.add was called
        mock_session.add.assert_called_once()
        
        # Verify the returned task has the correct attributes
        assert task.title == sample_task_data.title
        assert task.description == sample_task_data.description
        assert task.completed is False
        assert task.user_id == user_id

    @pytest.mark.asyncio
    async def test_create_task_with_none_description(
        self,
        repository: TaskRepository,
        mock_session: AsyncMock,
    ) -> None:
        """Test task creation with None description."""
        user_id = uuid4()
        task_data = TaskCreate(title="Task without description")

        mock_session.flush = AsyncMock()
        mock_session.refresh = AsyncMock()

        task = await repository.create(task_data, user_id)

        assert task.title == "Task without description"
        assert task.description is None
        assert task.user_id == user_id


class TestTaskRepositoryGetByUser:
    """Test TaskRepository.get_by_user method."""

    @pytest.mark.asyncio
    async def test_get_by_user_returns_tasks(
        self,
        repository: TaskRepository,
        mock_session: AsyncMock,
    ) -> None:
        """Test retrieving tasks for a user."""
        user_id = uuid4()
        
        # Create mock tasks
        mock_tasks = [
            Task(
                id=uuid4(),
                user_id=user_id,
                title=f"Task {i}",
                description=f"Description {i}",
                completed=False,
            )
            for i in range(3)
        ]

        # Mock the scalars result with all() method
        mock_scalars = MagicMock()
        mock_scalars.all = MagicMock(return_value=mock_tasks)
        
        # Mock the execute result
        mock_result = MagicMock()
        mock_result.scalars = MagicMock(return_value=mock_scalars)
        mock_session.execute = AsyncMock(return_value=mock_result)

        tasks = await repository.get_by_user(user_id)

        assert len(tasks) == 3
        assert all(task.user_id == user_id for task in tasks)
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_by_user_returns_empty_list(
        self,
        repository: TaskRepository,
        mock_session: AsyncMock,
    ) -> None:
        """Test retrieving tasks when user has no tasks."""
        user_id = uuid4()

        # Mock empty result with all() method
        mock_scalars = MagicMock()
        mock_scalars.all = MagicMock(return_value=[])
        
        mock_result = MagicMock()
        mock_result.scalars = MagicMock(return_value=mock_scalars)
        mock_session.execute = AsyncMock(return_value=mock_result)

        tasks = await repository.get_by_user(user_id)

        assert tasks == []
        assert len(tasks) == 0


class TestTaskRepositoryGetById:
    """Test TaskRepository.get_by_id method."""

    @pytest.mark.asyncio
    async def test_get_by_id_returns_task(
        self,
        repository: TaskRepository,
        mock_session: AsyncMock,
    ) -> None:
        """Test retrieving a specific task by ID."""
        task_id = uuid4()
        user_id = uuid4()
        
        mock_task = Task(
            id=task_id,
            user_id=user_id,
            title="Test Task",
            description="Test",
            completed=False,
        )

        # Mock the execute result
        mock_result = MagicMock()
        mock_result.scalar_one_or_none = MagicMock(return_value=mock_task)
        mock_session.execute = AsyncMock(return_value=mock_result)

        task = await repository.get_by_id(task_id, user_id)

        assert task is not None
        assert task.id == task_id
        assert task.user_id == user_id

    @pytest.mark.asyncio
    async def test_get_by_id_returns_none_when_not_found(
        self,
        repository: TaskRepository,
        mock_session: AsyncMock,
    ) -> None:
        """Test retrieving a non-existent task."""
        task_id = uuid4()
        user_id = uuid4()

        # Mock None result
        mock_result = MagicMock()
        mock_result.scalar_one_or_none = MagicMock(return_value=None)
        mock_session.execute = AsyncMock(return_value=mock_result)

        task = await repository.get_by_id(task_id, user_id)

        assert task is None


class TestTaskRepositoryUpdate:
    """Test TaskRepository.update method."""

    @pytest.mark.asyncio
    async def test_update_task_success(
        self,
        repository: TaskRepository,
        mock_session: AsyncMock,
    ) -> None:
        """Test successful task update."""
        task_id = uuid4()
        user_id = uuid4()
        
        update_data = TaskUpdate(
            title="Updated Title",
            description="Updated description",
        )

        mock_updated_task = Task(
            id=task_id,
            user_id=user_id,
            title=update_data.title,
            description=update_data.description,
            completed=False,
        )

        # Mock the execute result with returning
        mock_result = MagicMock()
        mock_result.scalar_one_or_none = MagicMock(return_value=mock_updated_task)
        mock_session.execute = AsyncMock(return_value=mock_result)
        mock_session.flush = AsyncMock()

        task = await repository.update(task_id, user_id, update_data)

        assert task is not None
        assert task.title == "Updated Title"
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_task_partial(
        self,
        repository: TaskRepository,
        mock_session: AsyncMock,
    ) -> None:
        """Test partial task update (only title)."""
        task_id = uuid4()
        user_id = uuid4()
        
        update_data = TaskUpdate(title="New Title Only")

        mock_result = MagicMock()
        mock_result.scalar_one_or_none = MagicMock(return_value=None)
        mock_session.execute = AsyncMock(return_value=mock_result)

        # When no task is found, should return None
        task = await repository.update(task_id, user_id, update_data)

        assert task is None

    @pytest.mark.asyncio
    async def test_update_task_no_fields(
        self,
        repository: TaskRepository,
        mock_session: AsyncMock,
    ) -> None:
        """Test update with no fields provided."""
        task_id = uuid4()
        user_id = uuid4()
        
        update_data = TaskUpdate()  # No fields set

        # Should call get_by_id instead of update
        mock_result = MagicMock()
        mock_result.scalar_one_or_none = MagicMock(return_value=None)
        mock_session.execute = AsyncMock(return_value=mock_result)

        task = await repository.update(task_id, user_id, update_data)

        assert task is None

    @pytest.mark.asyncio
    async def test_update_task_not_found(
        self,
        repository: TaskRepository,
        mock_session: AsyncMock,
    ) -> None:
        """Test update when task doesn't exist."""
        task_id = uuid4()
        user_id = uuid4()
        
        update_data = TaskUpdate(title="New Title")

        mock_result = MagicMock()
        mock_result.scalar_one_or_none = MagicMock(return_value=None)
        mock_session.execute = AsyncMock(return_value=mock_result)
        mock_session.flush = AsyncMock()

        task = await repository.update(task_id, user_id, update_data)

        assert task is None


class TestTaskRepositoryDelete:
    """Test TaskRepository.delete method."""

    @pytest.mark.asyncio
    async def test_delete_task_success(
        self,
        repository: TaskRepository,
        mock_session: AsyncMock,
    ) -> None:
        """Test successful task deletion."""
        task_id = uuid4()
        user_id = uuid4()

        # Mock successful delete (rowcount = 1)
        mock_result = MagicMock()
        mock_result.rowcount = 1
        mock_session.execute = AsyncMock(return_value=mock_result)
        mock_session.flush = AsyncMock()

        result = await repository.delete(task_id, user_id)

        assert result is True
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_task_not_found(
        self,
        repository: TaskRepository,
        mock_session: AsyncMock,
    ) -> None:
        """Test deletion when task doesn't exist."""
        task_id = uuid4()
        user_id = uuid4()

        # Mock no rows affected
        mock_result = MagicMock()
        mock_result.rowcount = 0
        mock_session.execute = AsyncMock(return_value=mock_result)
        mock_session.flush = AsyncMock()

        result = await repository.delete(task_id, user_id)

        assert result is False


class TestTaskRepositoryToggleCompletion:
    """Test TaskRepository.toggle_completion method."""

    @pytest.mark.asyncio
    async def test_toggle_completion_false_to_true(
        self,
        repository: TaskRepository,
        mock_session: AsyncMock,
    ) -> None:
        """Test toggling completion from False to True."""
        task_id = uuid4()
        user_id = uuid4()

        # Mock current task (completed=False)
        current_task = Task(
            id=task_id,
            user_id=user_id,
            title="Test",
            description="Test",
            completed=False,
        )

        # Mock toggled task (completed=True)
        toggled_task = Task(
            id=task_id,
            user_id=user_id,
            title="Test",
            description="Test",
            completed=True,
        )

        # First call returns current task, second returns toggled
        mock_result_current = MagicMock()
        mock_result_current.scalar_one_or_none = MagicMock(return_value=current_task)
        
        mock_result_toggle = MagicMock()
        mock_result_toggle.scalar_one_or_none = MagicMock(return_value=toggled_task)
        
        mock_session.execute = AsyncMock(side_effect=[mock_result_current, mock_result_toggle])
        mock_session.flush = AsyncMock()

        result = await repository.toggle_completion(task_id, user_id)

        assert result is not None
        assert result.completed is True

    @pytest.mark.asyncio
    async def test_toggle_completion_true_to_false(
        self,
        repository: TaskRepository,
        mock_session: AsyncMock,
    ) -> None:
        """Test toggling completion from True to False."""
        task_id = uuid4()
        user_id = uuid4()

        # Mock current task (completed=True)
        current_task = Task(
            id=task_id,
            user_id=user_id,
            title="Test",
            completed=True,
        )

        # Mock toggled task (completed=False)
        toggled_task = Task(
            id=task_id,
            user_id=user_id,
            title="Test",
            completed=False,
        )

        mock_result_current = MagicMock()
        mock_result_current.scalar_one_or_none = MagicMock(return_value=current_task)
        
        mock_result_toggle = MagicMock()
        mock_result_toggle.scalar_one_or_none = MagicMock(return_value=toggled_task)
        
        mock_session.execute = AsyncMock(side_effect=[mock_result_current, mock_result_toggle])
        mock_session.flush = AsyncMock()

        result = await repository.toggle_completion(task_id, user_id)

        assert result is not None
        assert result.completed is False

    @pytest.mark.asyncio
    async def test_toggle_completion_task_not_found(
        self,
        repository: TaskRepository,
        mock_session: AsyncMock,
    ) -> None:
        """Test toggling when task doesn't exist."""
        task_id = uuid4()
        user_id = uuid4()

        # Mock None result for get_by_id
        mock_result = MagicMock()
        mock_result.scalar_one_or_none = MagicMock(return_value=None)
        mock_session.execute = AsyncMock(return_value=mock_result)

        result = await repository.toggle_completion(task_id, user_id)

        assert result is None
