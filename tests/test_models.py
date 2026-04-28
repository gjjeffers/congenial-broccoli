from datetime import datetime, timezone

import pytest

from audhd_agent.models.domain import (
    Note,
    Project,
    ProjectStatus,
    ReengagementSummary,
    Task,
    TaskStatus,
    TaskType,
)


def _utcnow() -> datetime:
    return datetime.now(tz=timezone.utc)


class TestEnums:
    def test_project_status_string_values(self):
        assert ProjectStatus.ACTIVE == "active"
        assert ProjectStatus.STALLED == "stalled"
        assert ProjectStatus.COMPLETE == "complete"

    def test_task_type_string_values(self):
        assert TaskType.CORE == "core"
        assert TaskType.SUPPLEMENTARY == "supplementary"

    def test_task_status_string_values(self):
        assert TaskStatus.PENDING == "pending"
        assert TaskStatus.COMPLETE == "complete"

    def test_enum_usable_as_dict_key(self):
        d = {TaskType.CORE: "core tasks"}
        assert d[TaskType.CORE] == "core tasks"


class TestProjectDataclass:
    def test_constructs_with_all_fields(self):
        p = Project(
            user_id="u1",
            project_id="p1",
            name="Test Project",
            description="A project",
            created_at=_utcnow(),
            status=ProjectStatus.ACTIVE,
        )
        assert p.name == "Test Project"
        assert p.status == ProjectStatus.ACTIVE

    def test_status_field_comparable_to_string(self):
        p = Project("u1", "p1", "n", "d", _utcnow(), ProjectStatus.ACTIVE)
        assert p.status == "active"


class TestTaskDataclass:
    def test_constructs_with_completed_at_none(self):
        t = Task(
            project_id="proj1",
            task_id="t1",
            title="Write tests",
            description="",
            type=TaskType.SUPPLEMENTARY,
            status=TaskStatus.PENDING,
            created_at=_utcnow(),
            completed_at=None,
        )
        assert t.completed_at is None
        assert t.type == "supplementary"

    def test_constructs_with_completed_at_set(self):
        now = _utcnow()
        t = Task("p1", "t1", "title", "", TaskType.CORE, TaskStatus.COMPLETE, now, now)
        assert t.completed_at is not None


class TestNoteDataclass:
    def test_constructs(self):
        n = Note(project_id="p1", note_id="n1", content="hello", timestamp=_utcnow())
        assert n.content == "hello"


class TestReengagementSummary:
    def test_fields_accessible(self):
        project = Project("u1", "p1", "n", "d", _utcnow(), ProjectStatus.STALLED)
        summary = ReengagementSummary(
            project=project,
            pending_core_tasks=[],
            pending_supplementary_tasks=[],
            completed_task_count=3,
            total_task_count=5,
        )
        assert summary.project is project
        assert summary.completed_task_count == 3
        assert summary.total_task_count == 5
        assert summary.pending_supplementary_tasks == []
