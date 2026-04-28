from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from audhd_agent.exceptions import NotFoundError, ValidationError
from audhd_agent.models.domain import Project, ProjectStatus, ReengagementSummary, TaskStatus, TaskType
from audhd_agent.repositories.base import AbstractProjectRepository

if TYPE_CHECKING:
    from audhd_agent.services.task_service import TaskService


class ProjectService:
    def __init__(self, project_repo: AbstractProjectRepository) -> None:
        self._projects = project_repo

    def create_project(self, user_id: str, name: str, description: str) -> Project:
        if not name.strip():
            raise ValidationError("Project name cannot be empty")
        project = Project(
            user_id=user_id,
            project_id=str(uuid.uuid4()),
            name=name,
            description=description,
            created_at=datetime.now(tz=timezone.utc),
            status=ProjectStatus.ACTIVE,
        )
        self._projects.save(project)
        return project

    def get_project(self, project_id: str) -> Project:
        project = self._projects.find_by_id(project_id)
        if project is None:
            raise NotFoundError("project", project_id)
        return project

    def mark_stalled(self, project_id: str) -> Project:
        project = self.get_project(project_id)
        self._projects.update_status(project_id, ProjectStatus.STALLED)
        project.status = ProjectStatus.STALLED
        return project

    def mark_complete(self, project_id: str) -> Project:
        project = self.get_project(project_id)
        self._projects.update_status(project_id, ProjectStatus.COMPLETE)
        project.status = ProjectStatus.COMPLETE
        return project

    def list_projects_by_user(self, user_id: str) -> list[Project]:
        return self._projects.find_by_user(user_id)

    def get_reengagement_summary(
        self, project_id: str, task_service: TaskService
    ) -> ReengagementSummary:
        project = self.get_project(project_id)

        if project.status == ProjectStatus.STALLED:
            self._projects.update_status(project_id, ProjectStatus.ACTIVE)
            project.status = ProjectStatus.ACTIVE

        all_tasks = task_service.list_tasks(project_id)
        completed_count = sum(1 for t in all_tasks if t.status == TaskStatus.COMPLETE)

        pending_core = [
            t for t in task_service.list_tasks_by_type(project_id, TaskType.CORE)
            if t.status == TaskStatus.PENDING
        ]
        pending_supplementary = task_service.get_pending_supplementary_tasks(project_id)

        return ReengagementSummary(
            project=project,
            pending_core_tasks=pending_core,
            pending_supplementary_tasks=pending_supplementary,
            completed_task_count=completed_count,
            total_task_count=len(all_tasks),
        )
