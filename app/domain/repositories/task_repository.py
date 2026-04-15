from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.entities.task import Task, TaskStatus


class TaskRepository(ABC):
    """Port: abstract contract for task persistence."""

    @abstractmethod
    def create(self, task: Task) -> Task: ...

    @abstractmethod
    def get_by_id(self, task_id: str) -> Optional[Task]: ...

    @abstractmethod
    def get_all(self, status: Optional[TaskStatus] = None) -> List[Task]: ...

    @abstractmethod
    def update(self, task: Task) -> Task: ...

    @abstractmethod
    def delete(self, task_id: str) -> bool: ...
