"""AgileTask: the words we use to tell the user that a task is done."""

from app.logic import Task


def log_line(task: Task) -> str:
    """Return the line for the log."""
    return f"[LOG] Task completed: {task.title}"


def email_line(task: Task) -> str:
    """Return the line for the email message."""
    return f"[EMAIL] Sending email: task '{task.title}' is completed"
