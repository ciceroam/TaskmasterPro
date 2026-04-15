from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

from app.application.dtos.task_dto import (
    CreateTaskRequest,
    TaskResponse,
    UpdateTaskRequest,
)
from app.domain.entities.task import Task, TaskStatus
from app.domain.repositories.task_repository import TaskRepository


class TaskUseCases:
    """Application service that orchestrates task operations."""

    def __init__(self, repository: TaskRepository) -> None:
        self._repo = repository

    def create_task(self, dto: CreateTaskRequest) -> TaskResponse:
        task = Task(title=dto.title, description=dto.description)
        created = self._repo.create(task)
        return TaskResponse.model_validate(created.__dict__)

    def get_task(self, task_id: str) -> Optional[TaskResponse]:
        task = self._repo.get_by_id(task_id)
        if task is None:
            return None
        return TaskResponse.model_validate(task.__dict__)

    def list_tasks(self, status: Optional[TaskStatus] = None) -> List[TaskResponse]:
        tasks = self._repo.get_all(status=status)
        return [TaskResponse.model_validate(t.__dict__) for t in tasks]

    def update_task(
        self, task_id: str, dto: UpdateTaskRequest
    ) -> Optional[TaskResponse]:
        task = self._repo.get_by_id(task_id)
        if task is None:
            return None

        if dto.title is not None:
            task.title = dto.title
        if dto.description is not None:
            task.description = dto.description
        if dto.status is not None:
            task.status = dto.status

        task.updated_at = datetime.now(timezone.utc)
        updated = self._repo.update(task)
        return TaskResponse.model_validate(updated.__dict__)

    def delete_task(self, task_id: str) -> bool:
        return self._repo.delete(task_id)
