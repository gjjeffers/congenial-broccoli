from abc import ABC, abstractmethod
from datetime import datetime

from audhd_agent.models.domain import Note, Project, ProjectStatus, Task, TaskStatus, TaskType


class AbstractProjectRepository(ABC):
    @abstractmethod
    def save(self, project: Project) -> None: ...

    @abstractmethod
    def find_by_id(self, project_id: str) -> Project | None: ...

    @abstractmethod
    def find_by_user(self, user_id: str) -> list[Project]: ...

    @abstractmethod
    def update_status(self, project_id: str, status: ProjectStatus) -> None: ...


class AbstractTaskRepository(ABC):
    @abstractmethod
    def save(self, task: Task) -> None: ...

    @abstractmethod
    def find_by_id(self, task_id: str) -> Task | None: ...

    @abstractmethod
    def find_by_project(self, project_id: str) -> list[Task]: ...

    @abstractmethod
    def find_by_project_and_type(self, project_id: str, task_type: TaskType) -> list[Task]: ...

    @abstractmethod
    def update_status(
        self, task_id: str, status: TaskStatus, completed_at: datetime | None = None
    ) -> None: ...


class AbstractNoteRepository(ABC):
    @abstractmethod
    def save(self, note: Note) -> None: ...

    @abstractmethod
    def find_by_project(self, project_id: str) -> list[Note]: ...
