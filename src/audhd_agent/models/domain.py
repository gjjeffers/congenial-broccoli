import enum
from dataclasses import dataclass
from datetime import datetime


class ProjectStatus(str, enum.Enum):
    ACTIVE = "active"
    STALLED = "stalled"
    COMPLETE = "complete"


class TaskType(str, enum.Enum):
    CORE = "core"
    SUPPLEMENTARY = "supplementary"


class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETE = "complete"


@dataclass
class Project:
    user_id: str
    project_id: str
    name: str
    description: str
    created_at: datetime
    status: ProjectStatus


@dataclass
class Task:
    project_id: str
    task_id: str
    title: str
    description: str
    type: TaskType
    status: TaskStatus
    created_at: datetime
    completed_at: datetime | None


@dataclass
class Note:
    project_id: str
    note_id: str
    content: str
    timestamp: datetime


@dataclass
class ReengagementSummary:
    project: Project
    pending_core_tasks: list[Task]
    pending_supplementary_tasks: list[Task]
    completed_task_count: int
    total_task_count: int
