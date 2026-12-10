"""AgileTask: output formats for a completed task.

To add a new format, write a new Exporter class. Nothing else has to change
(Open-Closed Principle). See RD-004 in docs/RATIONALE.md.
"""

import json
from abc import ABC, abstractmethod

from app.logic import Task


class Exporter(ABC):
    """Interface for anything that turns a completed task into one line."""

    @abstractmethod
    def export(self, task: Task) -> str:
        """Return the task in this format."""


class LogTextExporter(Exporter):
    """The text line for the log."""

    def export(self, task: Task) -> str:
        return f"[LOG] Task completed: {task.title}"


class EmailTextExporter(Exporter):
    """The text line for the email message."""

    def export(self, task: Task) -> str:
        return f"[EMAIL] Sending email: task '{task.title}' is completed"


class JsonExporter(Exporter):
    """The task as one line of JSON, so other programs can read it."""

    def export(self, task: Task) -> str:
        return json.dumps(
            {
                "id": task.task_id,
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
            }
        )
