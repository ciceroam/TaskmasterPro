from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.application.dtos.task_dto import (
    CreateTaskRequest,
    TaskResponse,
    UpdateTaskRequest,
)
from app.application.use_cases.task_use_cases import TaskUseCases
from app.domain.entities.task import TaskStatus
from app.infrastructure.database.connection import get_db
from app.infrastructure.repositories.sqlalchemy_task_repository import (
    SQLAlchemyTaskRepository,
)

router = APIRouter(prefix="/api/v1/tasks", tags=["Tasks"])


def _get_use_cases(db: Session = Depends(get_db)) -> TaskUseCases:
    return TaskUseCases(repository=SQLAlchemyTaskRepository(db))


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
)
def create_task(
    body: CreateTaskRequest,
    use_cases: TaskUseCases = Depends(_get_use_cases),
) -> TaskResponse:
    return use_cases.create_task(body)


@router.get("/", response_model=List[TaskResponse], summary="List tasks")
def list_tasks(
    task_status: Optional[TaskStatus] = Query(
        default=None, alias="status", description="Filter by status"
    ),
    use_cases: TaskUseCases = Depends(_get_use_cases),
) -> List[TaskResponse]:
    return use_cases.list_tasks(status=task_status)


@router.get("/{task_id}", response_model=TaskResponse, summary="Get a task by ID")
def get_task(
    task_id: str,
    use_cases: TaskUseCases = Depends(_get_use_cases),
) -> TaskResponse:
    task = use_cases.get_task(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found",
        )
    return task


@router.patch("/{task_id}", response_model=TaskResponse, summary="Update a task")
def update_task(
    task_id: str,
    body: UpdateTaskRequest,
    use_cases: TaskUseCases = Depends(_get_use_cases),
) -> TaskResponse:
    task = use_cases.update_task(task_id, body)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found",
        )
    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
)
def delete_task(
    task_id: str,
    use_cases: TaskUseCases = Depends(_get_use_cases),
) -> Response:
    deleted = use_cases.delete_task(task_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
