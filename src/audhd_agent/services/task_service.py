from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from audhd_agent.exceptions import NotFoundError, ValidationError
from audhd_agent.models.domain import Task, TaskStatus, TaskType
from audhd_agent.repositories.base import AbstractProjectRepository, AbstractTaskRepository


class TaskService:
    def __init__(
        self,
        task_repo: AbstractTaskRepository,
        project_repo: AbstractProjectRepository,
    ) -> None:
        self._tasks = task_repo
        self._projects = project_repo

    def add_task(
        self,
        project_id: str,
        title: str,
        description: str,
        task_type: TaskType,
    ) -> Task:
        if not title.strip():
            raise ValidationError("Task title cannot be empty")
        if self._projects.find_by_id(project_id) is None:
            raise NotFoundError("project", project_id)
        task = Task(
            project_id=project_id,
            task_id=str(uuid.uuid4()),
            title=title,
            description=description,
            type=task_type,
            status=TaskStatus.PENDING,
            created_at=datetime.now(tz=timezone.utc),
            completed_at=None,
        )
        self._tasks.save(task)
        return task

    def complete_task(self, task_id: str) -> Task:
        task = self._tasks.find_by_id(task_id)
        if task is None:
            raise NotFoundError("task", task_id)
        completed_at = datetime.now(tz=timezone.utc)
        self._tasks.update_status(task_id, TaskStatus.COMPLETE, completed_at)
        task.status = TaskStatus.COMPLETE
        task.completed_at = completed_at
        return task

    def list_tasks(self, project_id: str) -> list[Task]:
        return self._tasks.find_by_project(project_id)

    def list_tasks_by_type(self, project_id: str, task_type: TaskType) -> list[Task]:
        return self._tasks.find_by_project_and_type(project_id, task_type)

    def get_pending_supplementary_tasks(self, project_id: str) -> list[Task]:
        return [
            t for t in self._tasks.find_by_project_and_type(project_id, TaskType.SUPPLEMENTARY)
            if t.status == TaskStatus.PENDING
        ]
