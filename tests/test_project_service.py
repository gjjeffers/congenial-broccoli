import pytest

from audhd_agent.exceptions import NotFoundError, ValidationError
from audhd_agent.models.domain import ProjectStatus, TaskType
from audhd_agent.services.project_service import ProjectService
from audhd_agent.services.task_service import TaskService

from conftest import InMemoryProjectRepository, InMemoryTaskRepository


class TestCreateProject:
    def test_returns_project_with_correct_fields(self, project_service: ProjectService):
        p = project_service.create_project("user-1", "My Project", "A description")
        assert p.user_id == "user-1"
        assert p.name == "My Project"
        assert p.description == "A description"
        assert p.status == ProjectStatus.ACTIVE

    def test_assigns_uuid_project_id(self, project_service: ProjectService):
        p = project_service.create_project("u1", "P1", "")
        assert len(p.project_id) == 36  # UUID4 string length

    def test_assigns_utc_created_at(self, project_service: ProjectService):
        from datetime import timezone
        p = project_service.create_project("u1", "P1", "")
        assert p.created_at.tzinfo is not None
        assert p.created_at.tzinfo == timezone.utc

    def test_empty_name_raises_validation_error(self, project_service: ProjectService):
        with pytest.raises(ValidationError):
            project_service.create_project("u1", "", "desc")

    def test_whitespace_name_raises_validation_error(self, project_service: ProjectService):
        with pytest.raises(ValidationError):
            project_service.create_project("u1", "   ", "desc")

    def test_project_is_persisted(self, project_service: ProjectService):
        p = project_service.create_project("u1", "P1", "")
        fetched = project_service.get_project(p.project_id)
        assert fetched.project_id == p.project_id


class TestGetProject:
    def test_returns_saved_project(self, project_service: ProjectService):
        p = project_service.create_project("u1", "P1", "")
        fetched = project_service.get_project(p.project_id)
        assert fetched.name == "P1"

    def test_missing_id_raises_not_found(self, project_service: ProjectService):
        with pytest.raises(NotFoundError) as exc_info:
            project_service.get_project("nonexistent-id")
        assert exc_info.value.resource == "project"
        assert exc_info.value.resource_id == "nonexistent-id"


class TestStatusTransitions:
    def test_mark_stalled(self, project_service: ProjectService):
        p = project_service.create_project("u1", "P", "")
        updated = project_service.mark_stalled(p.project_id)
        assert updated.status == ProjectStatus.STALLED

    def test_mark_complete(self, project_service: ProjectService):
        p = project_service.create_project("u1", "P", "")
        updated = project_service.mark_complete(p.project_id)
        assert updated.status == ProjectStatus.COMPLETE

    def test_mark_stalled_missing_project_raises(self, project_service: ProjectService):
        with pytest.raises(NotFoundError):
            project_service.mark_stalled("bad-id")

    def test_mark_complete_missing_project_raises(self, project_service: ProjectService):
        with pytest.raises(NotFoundError):
            project_service.mark_complete("bad-id")


class TestListProjectsByUser:
    def test_returns_only_user_projects(self, project_service: ProjectService):
        project_service.create_project("user-a", "A1", "")
        project_service.create_project("user-a", "A2", "")
        project_service.create_project("user-b", "B1", "")
        result = project_service.list_projects_by_user("user-a")
        assert len(result) == 2
        assert all(p.user_id == "user-a" for p in result)

    def test_returns_empty_for_unknown_user(self, project_service: ProjectService):
        assert project_service.list_projects_by_user("nobody") == []


class TestReengagementSummary:
    def test_surfaces_pending_supplementary_tasks(self):
        proj_repo = InMemoryProjectRepository()
        task_repo = InMemoryTaskRepository()
        proj_svc = ProjectService(proj_repo)
        task_svc = TaskService(task_repo, proj_repo)

        p = proj_svc.create_project("u1", "P", "")
        task_svc.add_task(p.project_id, "Core thing", "", TaskType.CORE)
        task_svc.add_task(p.project_id, "Write tests", "", TaskType.SUPPLEMENTARY)
        task_svc.add_task(p.project_id, "Write docs", "", TaskType.SUPPLEMENTARY)

        summary = proj_svc.get_reengagement_summary(p.project_id, task_svc)
        assert len(summary.pending_supplementary_tasks) == 2
        assert len(summary.pending_core_tasks) == 1

    def test_marks_stalled_project_as_active(self):
        proj_repo = InMemoryProjectRepository()
        task_repo = InMemoryTaskRepository()
        proj_svc = ProjectService(proj_repo)
        task_svc = TaskService(task_repo, proj_repo)

        p = proj_svc.create_project("u1", "P", "")
        proj_svc.mark_stalled(p.project_id)

        summary = proj_svc.get_reengagement_summary(p.project_id, task_svc)
        assert summary.project.status == ProjectStatus.ACTIVE

    def test_counts_are_correct(self):
        proj_repo = InMemoryProjectRepository()
        task_repo = InMemoryTaskRepository()
        proj_svc = ProjectService(proj_repo)
        task_svc = TaskService(task_repo, proj_repo)

        p = proj_svc.create_project("u1", "P", "")
        t1 = task_svc.add_task(p.project_id, "Core 1", "", TaskType.CORE)
        task_svc.add_task(p.project_id, "Supp 1", "", TaskType.SUPPLEMENTARY)
        task_svc.complete_task(t1.task_id)

        summary = proj_svc.get_reengagement_summary(p.project_id, task_svc)
        assert summary.completed_task_count == 1
        assert summary.total_task_count == 2

    def test_raises_not_found_for_missing_project(self):
        proj_repo = InMemoryProjectRepository()
        task_repo = InMemoryTaskRepository()
        proj_svc = ProjectService(proj_repo)
        task_svc = TaskService(task_repo, proj_repo)

        with pytest.raises(NotFoundError):
            proj_svc.get_reengagement_summary("ghost", task_svc)
