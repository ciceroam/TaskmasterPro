from __future__ import annotations

from typing import Dict, List, Optional
from unittest.mock import MagicMock

import pytest

from app.application.dtos.task_dto import CreateTaskRequest, UpdateTaskRequest
from app.application.use_cases.task_use_cases import TaskUseCases
from app.domain.entities.task import Task, TaskStatus
from app.domain.repositories.task_repository import TaskRepository


class FakeTaskRepository(TaskRepository):
    """In-memory fake for unit testing."""

    def __init__(self) -> None:
        self._store: Dict[str, Task] = {}

    def create(self, task: Task) -> Task:
        self._store[task.id] = task
        return task

    def get_by_id(self, task_id: str) -> Optional[Task]:
        return self._store.get(task_id)

    def get_all(self, status: Optional[TaskStatus] = None) -> List[Task]:
        tasks = list(self._store.values())
        if status is not None:
            tasks = [t for t in tasks if t.status == status]
        return sorted(tasks, key=lambda t: t.created_at, reverse=True)

    def update(self, task: Task) -> Task:
        self._store[task.id] = task
        return task

    def delete(self, task_id: str) -> bool:
        return self._store.pop(task_id, None) is not None


@pytest.fixture()
def use_cases() -> TaskUseCases:
    return TaskUseCases(repository=FakeTaskRepository())


class TestCreateTask:
    def test_creates_task_with_pending_status(self, use_cases: TaskUseCases) -> None:
        # Arrange
        dto = CreateTaskRequest(title="Write tests", description="TDD first")

        # Act
        result = use_cases.create_task(dto)

        # Assert
        assert result.title == "Write tests"
        assert result.description == "TDD first"
        assert result.status == TaskStatus.PENDING
        assert result.id is not None

    def test_creates_task_with_empty_description(self, use_cases: TaskUseCases) -> None:
        dto = CreateTaskRequest(title="Minimal task")
        result = use_cases.create_task(dto)
        assert result.description == ""


class TestGetTask:
    def test_returns_existing_task(self, use_cases: TaskUseCases) -> None:
        created = use_cases.create_task(CreateTaskRequest(title="Find me"))
        result = use_cases.get_task(created.id)
        assert result is not None
        assert result.id == created.id

    def test_returns_none_for_missing_task(self, use_cases: TaskUseCases) -> None:
        assert use_cases.get_task("nonexistent") is None


class TestListTasks:
    def test_returns_all_tasks(self, use_cases: TaskUseCases) -> None:
        use_cases.create_task(CreateTaskRequest(title="Task 1"))
        use_cases.create_task(CreateTaskRequest(title="Task 2"))
        result = use_cases.list_tasks()
        assert len(result) == 2

    def test_filters_by_status(self, use_cases: TaskUseCases) -> None:
        use_cases.create_task(CreateTaskRequest(title="Task 1"))
        task2 = use_cases.create_task(CreateTaskRequest(title="Task 2"))
        use_cases.update_task(
            task2.id, UpdateTaskRequest(status=TaskStatus.COMPLETED)
        )

        pending = use_cases.list_tasks(status=TaskStatus.PENDING)
        completed = use_cases.list_tasks(status=TaskStatus.COMPLETED)

        assert len(pending) == 1
        assert len(completed) == 1
        assert pending[0].title == "Task 1"
        assert completed[0].title == "Task 2"

    def test_returns_empty_list_when_no_tasks(self, use_cases: TaskUseCases) -> None:
        assert use_cases.list_tasks() == []


class TestUpdateTask:
    def test_updates_title(self, use_cases: TaskUseCases) -> None:
        created = use_cases.create_task(CreateTaskRequest(title="Old"))
        result = use_cases.update_task(created.id, UpdateTaskRequest(title="New"))
        assert result is not None
        assert result.title == "New"
        assert result.updated_at is not None

    def test_updates_status_to_completed(self, use_cases: TaskUseCases) -> None:
        created = use_cases.create_task(CreateTaskRequest(title="Do it"))
        result = use_cases.update_task(
            created.id, UpdateTaskRequest(status=TaskStatus.COMPLETED)
        )
        assert result is not None
        assert result.status == TaskStatus.COMPLETED

    def test_returns_none_for_missing_task(self, use_cases: TaskUseCases) -> None:
        assert use_cases.update_task("nope", UpdateTaskRequest(title="X")) is None


class TestDeleteTask:
    def test_deletes_existing_task(self, use_cases: TaskUseCases) -> None:
        created = use_cases.create_task(CreateTaskRequest(title="Bye"))
        assert use_cases.delete_task(created.id) is True
        assert use_cases.get_task(created.id) is None

    def test_returns_false_for_missing_task(self, use_cases: TaskUseCases) -> None:
        assert use_cases.delete_task("ghost") is False
