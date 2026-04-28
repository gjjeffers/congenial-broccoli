import dataclasses
from datetime import datetime

from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database

from audhd_agent.models.domain import (
    Note,
    Project,
    ProjectStatus,
    Task,
    TaskStatus,
    TaskType,
)
from audhd_agent.repositories.base import (
    AbstractNoteRepository,
    AbstractProjectRepository,
    AbstractTaskRepository,
)

MONGODB_URI: str = "mongodb://localhost:27017"
DATABASE_NAME: str = "audhd_agent"


def get_database(uri: str = MONGODB_URI) -> Database:
    client: MongoClient = MongoClient(uri)
    return client[DATABASE_NAME]


def _project_to_doc(project: Project) -> dict:
    doc = dataclasses.asdict(project)
    doc["_id"] = doc.pop("project_id")
    doc["status"] = project.status.value
    return doc


def _doc_to_project(doc: dict) -> Project:
    return Project(
        user_id=doc["user_id"],
        project_id=doc["_id"],
        name=doc["name"],
        description=doc["description"],
        created_at=doc["created_at"],
        status=ProjectStatus(doc["status"]),
    )


def _task_to_doc(task: Task) -> dict:
    doc = dataclasses.asdict(task)
    doc["_id"] = doc.pop("task_id")
    doc["type"] = task.type.value
    doc["status"] = task.status.value
    if doc.get("completed_at") is None:
        doc.pop("completed_at", None)
    return doc


def _doc_to_task(doc: dict) -> Task:
    return Task(
        project_id=doc["project_id"],
        task_id=doc["_id"],
        title=doc["title"],
        description=doc["description"],
        type=TaskType(doc["type"]),
        status=TaskStatus(doc["status"]),
        created_at=doc["created_at"],
        completed_at=doc.get("completed_at"),
    )


def _note_to_doc(note: Note) -> dict:
    doc = dataclasses.asdict(note)
    doc["_id"] = doc.pop("note_id")
    return doc


def _doc_to_note(doc: dict) -> Note:
    return Note(
        project_id=doc["project_id"],
        note_id=doc["_id"],
        content=doc["content"],
        timestamp=doc["timestamp"],
    )


class MongoProjectRepository(AbstractProjectRepository):
    def __init__(self, db: Database) -> None:
        self._col: Collection = db["projects"]

    def save(self, project: Project) -> None:
        doc = _project_to_doc(project)
        self._col.replace_one({"_id": doc["_id"]}, doc, upsert=True)

    def find_by_id(self, project_id: str) -> Project | None:
        doc = self._col.find_one({"_id": project_id})
        return _doc_to_project(doc) if doc else None

    def find_by_user(self, user_id: str) -> list[Project]:
        return [_doc_to_project(doc) for doc in self._col.find({"user_id": user_id})]

    def update_status(self, project_id: str, status: ProjectStatus) -> None:
        self._col.update_one({"_id": project_id}, {"$set": {"status": status.value}})


class MongoTaskRepository(AbstractTaskRepository):
    def __init__(self, db: Database) -> None:
        self._col: Collection = db["tasks"]

    def save(self, task: Task) -> None:
        doc = _task_to_doc(task)
        self._col.replace_one({"_id": doc["_id"]}, doc, upsert=True)

    def find_by_id(self, task_id: str) -> Task | None:
        doc = self._col.find_one({"_id": task_id})
        return _doc_to_task(doc) if doc else None

    def find_by_project(self, project_id: str) -> list[Task]:
        return [_doc_to_task(doc) for doc in self._col.find({"project_id": project_id})]

    def find_by_project_and_type(self, project_id: str, task_type: TaskType) -> list[Task]:
        return [
            _doc_to_task(doc)
            for doc in self._col.find({"project_id": project_id, "type": task_type.value})
        ]

    def update_status(
        self, task_id: str, status: TaskStatus, completed_at: datetime | None = None
    ) -> None:
        update: dict = {"$set": {"status": status.value}}
        if completed_at is not None:
            update["$set"]["completed_at"] = completed_at
        self._col.update_one({"_id": task_id}, update)


class MongoNoteRepository(AbstractNoteRepository):
    def __init__(self, db: Database) -> None:
        self._col: Collection = db["notes"]

    def save(self, note: Note) -> None:
        doc = _note_to_doc(note)
        self._col.replace_one({"_id": doc["_id"]}, doc, upsert=True)

    def find_by_project(self, project_id: str) -> list[Note]:
        return [
            _doc_to_note(doc)
            for doc in self._col.find({"project_id": project_id}, sort=[("timestamp", 1)])
        ]
