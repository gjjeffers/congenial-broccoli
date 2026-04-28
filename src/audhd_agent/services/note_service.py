from __future__ import annotations

import uuid
from datetime import datetime, timezone

from audhd_agent.exceptions import NotFoundError, ValidationError
from audhd_agent.models.domain import Note
from audhd_agent.repositories.base import AbstractNoteRepository, AbstractProjectRepository


class NoteService:
    def __init__(
        self,
        note_repo: AbstractNoteRepository,
        project_repo: AbstractProjectRepository,
    ) -> None:
        self._notes = note_repo
        self._projects = project_repo

    def add_note(self, project_id: str, content: str) -> Note:
        if not content.strip():
            raise ValidationError("Note content cannot be empty")
        if self._projects.find_by_id(project_id) is None:
            raise NotFoundError("project", project_id)
        note = Note(
            project_id=project_id,
            note_id=str(uuid.uuid4()),
            content=content,
            timestamp=datetime.now(tz=timezone.utc),
        )
        self._notes.save(note)
        return note

    def get_notes(self, project_id: str) -> list[Note]:
        return self._notes.find_by_project(project_id)
