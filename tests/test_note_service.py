import time

import pytest

from audhd_agent.exceptions import NotFoundError, ValidationError
from audhd_agent.services.note_service import NoteService
from audhd_agent.services.project_service import ProjectService


class TestAddNote:
    def test_returns_note_with_correct_fields(
        self, note_service: NoteService, project_service: ProjectService
    ):
        p = project_service.create_project("u1", "P", "")
        n = note_service.add_note(p.project_id, "Remember this")
        assert n.project_id == p.project_id
        assert n.content == "Remember this"
        assert len(n.note_id) == 36

    def test_assigns_utc_timestamp(
        self, note_service: NoteService, project_service: ProjectService
    ):
        from datetime import timezone
        p = project_service.create_project("u1", "P", "")
        n = note_service.add_note(p.project_id, "note")
        assert n.timestamp.tzinfo == timezone.utc

    def test_non_existent_project_raises_not_found(self, note_service: NoteService):
        with pytest.raises(NotFoundError) as exc_info:
            note_service.add_note("ghost-project", "hello")
        assert exc_info.value.resource == "project"

    def test_empty_content_raises_validation_error(
        self, note_service: NoteService, project_service: ProjectService
    ):
        p = project_service.create_project("u1", "P", "")
        with pytest.raises(ValidationError):
            note_service.add_note(p.project_id, "")

    def test_whitespace_content_raises_validation_error(
        self, note_service: NoteService, project_service: ProjectService
    ):
        p = project_service.create_project("u1", "P", "")
        with pytest.raises(ValidationError):
            note_service.add_note(p.project_id, "   ")


class TestGetNotes:
    def test_returns_notes_for_project(
        self, note_service: NoteService, project_service: ProjectService
    ):
        p = project_service.create_project("u1", "P", "")
        note_service.add_note(p.project_id, "First note")
        note_service.add_note(p.project_id, "Second note")
        notes = note_service.get_notes(p.project_id)
        assert len(notes) == 2

    def test_notes_ordered_by_timestamp_ascending(
        self, note_service: NoteService, project_service: ProjectService
    ):
        from datetime import datetime, timedelta, timezone
        from conftest import InMemoryNoteRepository, InMemoryProjectRepository

        proj_repo = InMemoryProjectRepository()
        note_repo = InMemoryNoteRepository()
        svc = NoteService(note_repo, proj_repo)
        from audhd_agent.services.project_service import ProjectService as PS
        p = PS(proj_repo).create_project("u1", "P", "")

        now = datetime.now(tz=timezone.utc)
        from audhd_agent.models.domain import Note
        import uuid
        n1 = Note(p.project_id, str(uuid.uuid4()), "first", now)
        n2 = Note(p.project_id, str(uuid.uuid4()), "second", now + timedelta(seconds=1))
        n3 = Note(p.project_id, str(uuid.uuid4()), "third", now + timedelta(seconds=2))
        note_repo.save(n3)
        note_repo.save(n1)
        note_repo.save(n2)

        notes = svc.get_notes(p.project_id)
        assert [n.content for n in notes] == ["first", "second", "third"]

    def test_returns_empty_for_project_with_no_notes(
        self, note_service: NoteService, project_service: ProjectService
    ):
        p = project_service.create_project("u1", "P", "")
        assert note_service.get_notes(p.project_id) == []

    def test_notes_scoped_to_project(
        self, note_service: NoteService, project_service: ProjectService
    ):
        p1 = project_service.create_project("u1", "P1", "")
        p2 = project_service.create_project("u1", "P2", "")
        note_service.add_note(p1.project_id, "note for p1")
        assert note_service.get_notes(p2.project_id) == []
