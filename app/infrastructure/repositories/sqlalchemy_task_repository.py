from __future__ import annotations

from typing import List, Optional

from sqlalchemy.orm import Session

from app.domain.entities.task import Task, TaskStatus
from app.domain.repositories.task_repository import TaskRepository
from app.infrastructure.database.models import TaskModel


class SQLAlchemyTaskRepository(TaskRepository):
    """Adapter: concrete repository backed by SQLAlchemy."""

    def __init__(self, session: Session) -> None:
        self._session = session

    # ---- mappers ----

    @staticmethod
    def _to_entity(model: TaskModel) -> Task:
        return Task(
            id=model.id,
            title=model.title,
            description=model.description,
            status=model.status,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def _to_model(entity: Task) -> TaskModel:
        return TaskModel(
            id=entity.id,
            title=entity.title,
            description=entity.description,
            status=entity.status,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    # ---- CRUD ----

    def create(self, task: Task) -> Task:
        model = self._to_model(task)
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return self._to_entity(model)

    def get_by_id(self, task_id: str) -> Optional[Task]:
        model = self._session.get(TaskModel, task_id)
        return self._to_entity(model) if model else None

    def get_all(self, status: Optional[TaskStatus] = None) -> List[Task]:
        query = self._session.query(TaskModel)
        if status is not None:
            query = query.filter(TaskModel.status == status)
        query = query.order_by(TaskModel.created_at.desc())
        return [self._to_entity(m) for m in query.all()]

    def update(self, task: Task) -> Task:
        model = self._session.get(TaskModel, task.id)
        if model is None:
            raise ValueError(f"Task {task.id} not found")
        model.title = task.title
        model.description = task.description
        model.status = task.status
        model.updated_at = task.updated_at
        self._session.commit()
        self._session.refresh(model)
        return self._to_entity(model)

    def delete(self, task_id: str) -> bool:
        model = self._session.get(TaskModel, task_id)
        if model is None:
            return False
        self._session.delete(model)
        self._session.commit()
        return True
