"""
Public interface consumed by the CLI layer.
All dependency wiring lives here; callers import only from this module.
"""
from __future__ import annotations

import os

from audhd_agent.models.domain import (
    Note,
    Project,
    ReengagementSummary,
    Task,
    TaskType,
)
from audhd_agent.services.note_service import NoteService
from audhd_agent.services.project_service import ProjectService
from audhd_agent.services.task_service import TaskService


def _build_services(
    mongodb_uri: str | None = None,
) -> tuple[ProjectService, TaskService, NoteService]:
    # Lazy import so tests can monkeypatch this function before pymongo loads.
    from audhd_agent.repositories.mongodb import (
        MONGODB_URI,
        MongoNoteRepository,
        MongoProjectRepository,
        MongoTaskRepository,
        get_database,
    )
    uri = mongodb_uri or os.environ.get("AUDHD_AGENT_MONGODB_URI", MONGODB_URI)
    db = get_database(uri)
    proj_repo = MongoProjectRepository(db)
    task_repo = MongoTaskRepository(db)
    note_repo = MongoNoteRepository(db)
    return (
        ProjectService(proj_repo),
        TaskService(task_repo, proj_repo),
        NoteService(note_repo, proj_repo),
    )


def create_project(user_id: str, name: str, description: str) -> Project:
    project_svc, _, _ = _build_services()
    return project_svc.create_project(user_id, name, description)


def get_project(project_id: str) -> Project:
    project_svc, _, _ = _build_services()
    return project_svc.get_project(project_id)


def add_task(
    project_id: str, title: str, description: str, task_type: TaskType
) -> Task:
    _, task_svc, _ = _build_services()
    return task_svc.add_task(project_id, title, description, task_type)


def complete_task(task_id: str) -> Task:
    _, task_svc, _ = _build_services()
    return task_svc.complete_task(task_id)


def list_tasks(project_id: str, task_type: TaskType | None = None) -> list[Task]:
    _, task_svc, _ = _build_services()
    if task_type is not None:
        return task_svc.list_tasks_by_type(project_id, task_type)
    return task_svc.list_tasks(project_id)


def add_note(project_id: str, content: str) -> Note:
    _, _, note_svc = _build_services()
    return note_svc.add_note(project_id, content)


def get_notes(project_id: str) -> list[Note]:
    _, _, note_svc = _build_services()
    return note_svc.get_notes(project_id)


def reengage_project(project_id: str) -> ReengagementSummary:
    project_svc, task_svc, _ = _build_services()
    return project_svc.get_reengagement_summary(project_id, task_svc)
