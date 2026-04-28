"""
Interface layer tests — no MongoDB required.
We monkeypatch _build_services to inject in-memory stub repos.
"""
import pytest

from audhd_agent.exceptions import NotFoundError, ValidationError
from audhd_agent.models.domain import ProjectStatus
from audhd_agent.services.note_service import NoteService
from audhd_agent.services.project_service import ProjectService
from audhd_agent.services.task_service import TaskService

from conftest import InMemoryNoteRepository, InMemoryProjectRepository, InMemoryTaskRepository


def _make_services():
    proj_repo = InMemoryProjectRepository()
    task_repo = InMemoryTaskRepository()
    note_repo = InMemoryNoteRepository()
    return (
        ProjectService(proj_repo),
        TaskService(task_repo, proj_repo),
        NoteService(note_repo, proj_repo),
    )


@pytest.fixture(autouse=True)
def patch_build_services(monkeypatch):
    import audhd_agent.interface.api as api_module
    monkeypatch.setattr(api_module, "_build_services", lambda uri=None: _make_services())


class TestCreateProject:
    def test_returns_project(self):
        from audhd_agent.interface.api import create_project
        p = create_project("user-1", "Interface Project", "desc")
        assert p.name == "Interface Project"
        assert p.user_id == "user-1"
        assert p.status == ProjectStatus.ACTIVE

    def test_empty_name_raises(self):
        from audhd_agent.interface.api import create_project
        with pytest.raises(ValidationError):
            create_project("u1", "", "desc")


class TestGetProject:
    def test_get_project_not_found_raises(self):
        from audhd_agent.interface.api import get_project
        with pytest.raises(NotFoundError):
            get_project("nonexistent")

    def test_create_then_get_roundtrip(self):
        from audhd_agent.interface.api import create_project, get_project

        # Note: each call gets its own _build_services() invocation with fresh in-memory repos,
        # so we test create and get against the same service instance via the fixture.
        # For a true roundtrip, we call into the same service directly.
        proj_repo = InMemoryProjectRepository()
        task_repo = InMemoryTaskRepository()
        note_repo = InMemoryNoteRepository()
        services = (
            ProjectService(proj_repo),
            TaskService(task_repo, proj_repo),
            NoteService(note_repo, proj_repo),
        )

        import audhd_agent.interface.api as api_module
        import unittest.mock as mock
        with mock.patch.object(api_module, "_build_services", return_value=services):
            p = create_project("u1", "My Project", "desc")
            fetched = get_project(p.project_id)
        assert fetched.project_id == p.project_id
        assert fetched.name == "My Project"
