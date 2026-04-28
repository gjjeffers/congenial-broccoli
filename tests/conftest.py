from datetime import datetime

import pytest

from audhd_agent.models.domain import Note, Project, ProjectStatus, Task, TaskStatus, TaskType
from audhd_agent.repositories.base import (
    AbstractNoteRepository,
    AbstractProjectRepository,
    AbstractTaskRepository,
)
from audhd_agent.services.note_service import NoteService
from audhd_agent.services.project_service import ProjectService
from audhd_agent.services.task_service import TaskService


class InMemoryProjectRepository(AbstractProjectRepository):
    def __init__(self) -> None:
        self._store: dict[str, Project] = {}

    def save(self, project: Project) -> None:
        self._store[project.project_id] = project

    def find_by_id(self, project_id: str) -> Project | None:
        return self._store.get(project_id)

    def find_by_user(self, user_id: str) -> list[Project]:
        return [p for p in self._store.values() if p.user_id == user_id]

    def update_status(self, project_id: str, status: ProjectStatus) -> None:
        if project_id in self._store:
            self._store[project_id].status = status


class InMemoryTaskRepository(AbstractTaskRepository):
    def __init__(self) -> None:
        self._store: dict[str, Task] = {}

    def save(self, task: Task) -> None:
        self._store[task.task_id] = task

    def find_by_id(self, task_id: str) -> Task | None:
        return self._store.get(task_id)

    def find_by_project(self, project_id: str) -> list[Task]:
        return [t for t in self._store.values() if t.project_id == project_id]

    def find_by_project_and_type(self, project_id: str, task_type: TaskType) -> list[Task]:
        return [
            t for t in self._store.values()
            if t.project_id == project_id and t.type == task_type
        ]

    def update_status(
        self, task_id: str, status: TaskStatus, completed_at: datetime | None = None
    ) -> None:
        if task_id in self._store:
            self._store[task_id].status = status
            self._store[task_id].completed_at = completed_at


class InMemoryNoteRepository(AbstractNoteRepository):
    def __init__(self) -> None:
        self._store: dict[str, Note] = {}

    def save(self, note: Note) -> None:
        self._store[note.note_id] = note

    def find_by_project(self, project_id: str) -> list[Note]:
        return sorted(
            [n for n in self._store.values() if n.project_id == project_id],
            key=lambda n: n.timestamp,
        )


@pytest.fixture
def stub_project_repo() -> InMemoryProjectRepository:
    return InMemoryProjectRepository()


@pytest.fixture
def stub_task_repo() -> InMemoryTaskRepository:
    return InMemoryTaskRepository()


@pytest.fixture
def stub_note_repo() -> InMemoryNoteRepository:
    return InMemoryNoteRepository()


@pytest.fixture
def project_service(stub_project_repo: InMemoryProjectRepository) -> ProjectService:
    return ProjectService(stub_project_repo)


@pytest.fixture
def task_service(
    stub_task_repo: InMemoryTaskRepository,
    stub_project_repo: InMemoryProjectRepository,
) -> TaskService:
    return TaskService(stub_task_repo, stub_project_repo)


@pytest.fixture
def note_service(
    stub_note_repo: InMemoryNoteRepository,
    stub_project_repo: InMemoryProjectRepository,
) -> NoteService:
    return NoteService(stub_note_repo, stub_project_repo)
