import pytest

from audhd_agent.exceptions import NotFoundError, ValidationError
from audhd_agent.models.domain import TaskStatus, TaskType
from audhd_agent.services.project_service import ProjectService
from audhd_agent.services.task_service import TaskService


class TestAddTask:
    def test_returns_task_with_correct_fields(
        self, task_service: TaskService, project_service: ProjectService
    ):
        p = project_service.create_project("u1", "P", "")
        t = task_service.add_task(p.project_id, "Write tests", "desc", TaskType.SUPPLEMENTARY)
        assert t.project_id == p.project_id
        assert t.title == "Write tests"
        assert t.type == TaskType.SUPPLEMENTARY
        assert t.status == TaskStatus.PENDING
        assert t.completed_at is None

    def test_assigns_uuid_task_id(self, task_service: TaskService, project_service: ProjectService):
        p = project_service.create_project("u1", "P", "")
        t = task_service.add_task(p.project_id, "T", "", TaskType.CORE)
        assert len(t.task_id) == 36

    def test_assigns_utc_created_at(
        self, task_service: TaskService, project_service: ProjectService
    ):
        from datetime import timezone
        p = project_service.create_project("u1", "P", "")
        t = task_service.add_task(p.project_id, "T", "", TaskType.CORE)
        assert t.created_at.tzinfo == timezone.utc

    def test_non_existent_project_raises_not_found(self, task_service: TaskService):
        with pytest.raises(NotFoundError) as exc_info:
            task_service.add_task("ghost-id", "T", "", TaskType.CORE)
        assert exc_info.value.resource == "project"

    def test_empty_title_raises_validation_error(
        self, task_service: TaskService, project_service: ProjectService
    ):
        p = project_service.create_project("u1", "P", "")
        with pytest.raises(ValidationError):
            task_service.add_task(p.project_id, "", "", TaskType.CORE)

    def test_whitespace_title_raises_validation_error(
        self, task_service: TaskService, project_service: ProjectService
    ):
        p = project_service.create_project("u1", "P", "")
        with pytest.raises(ValidationError):
            task_service.add_task(p.project_id, "  ", "", TaskType.CORE)


class TestCompleteTask:
    def test_sets_status_complete(
        self, task_service: TaskService, project_service: ProjectService
    ):
        p = project_service.create_project("u1", "P", "")
        t = task_service.add_task(p.project_id, "T", "", TaskType.CORE)
        completed = task_service.complete_task(t.task_id)
        assert completed.status == TaskStatus.COMPLETE

    def test_stamps_completed_at(
        self, task_service: TaskService, project_service: ProjectService
    ):
        from datetime import timezone
        p = project_service.create_project("u1", "P", "")
        t = task_service.add_task(p.project_id, "T", "", TaskType.CORE)
        completed = task_service.complete_task(t.task_id)
        assert completed.completed_at is not None
        assert completed.completed_at.tzinfo == timezone.utc

    def test_missing_task_raises_not_found(self, task_service: TaskService):
        with pytest.raises(NotFoundError) as exc_info:
            task_service.complete_task("ghost-task")
        assert exc_info.value.resource == "task"


class TestListTasks:
    def test_list_tasks_returns_all_for_project(
        self, task_service: TaskService, project_service: ProjectService
    ):
        p = project_service.create_project("u1", "P", "")
        task_service.add_task(p.project_id, "T1", "", TaskType.CORE)
        task_service.add_task(p.project_id, "T2", "", TaskType.SUPPLEMENTARY)
        assert len(task_service.list_tasks(p.project_id)) == 2

    def test_list_tasks_by_type_filters_correctly(
        self, task_service: TaskService, project_service: ProjectService
    ):
        p = project_service.create_project("u1", "P", "")
        task_service.add_task(p.project_id, "Core", "", TaskType.CORE)
        task_service.add_task(p.project_id, "Supp", "", TaskType.SUPPLEMENTARY)
        core_tasks = task_service.list_tasks_by_type(p.project_id, TaskType.CORE)
        assert len(core_tasks) == 1
        assert core_tasks[0].type == TaskType.CORE

    def test_list_tasks_only_returns_own_project_tasks(
        self, task_service: TaskService, project_service: ProjectService
    ):
        p1 = project_service.create_project("u1", "P1", "")
        p2 = project_service.create_project("u1", "P2", "")
        task_service.add_task(p1.project_id, "T", "", TaskType.CORE)
        assert task_service.list_tasks(p2.project_id) == []


class TestGetPendingSupplementaryTasks:
    def test_excludes_completed_supplementary(
        self, task_service: TaskService, project_service: ProjectService
    ):
        p = project_service.create_project("u1", "P", "")
        t1 = task_service.add_task(p.project_id, "Docs", "", TaskType.SUPPLEMENTARY)
        task_service.add_task(p.project_id, "Tests", "", TaskType.SUPPLEMENTARY)
        task_service.complete_task(t1.task_id)

        pending = task_service.get_pending_supplementary_tasks(p.project_id)
        assert len(pending) == 1
        assert pending[0].title == "Tests"

    def test_excludes_core_tasks(
        self, task_service: TaskService, project_service: ProjectService
    ):
        p = project_service.create_project("u1", "P", "")
        task_service.add_task(p.project_id, "Core work", "", TaskType.CORE)
        assert task_service.get_pending_supplementary_tasks(p.project_id) == []
