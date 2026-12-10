"""Tests for the task logic and the notifications."""

import io
import unittest
from contextlib import redirect_stdout

from app.exporters import EmailTextExporter, LogTextExporter
from app.logic import Notifier, Task, TaskManager, TaskNotFoundError
from app.notifiers import PrintNotifier


class PushNotifier(Notifier):
    """A new channel written only here. TaskManager is not changed for it."""

    def __init__(self) -> None:
        self.sent: list[str] = []

    def notify(self, task: Task) -> None:
        self.sent.append(f"[PUSH] {task.title} is done")


class TestTaskManager(unittest.TestCase):
    """Adding, finding, listing and completing tasks."""

    def setUp(self):
        self.manager = TaskManager()
        self.task = self.manager.add_task("Write report")

    def test_add_task_returns_task_with_id_and_title(self):
        """The first task gets id 1 and keeps its title."""
        self.assertEqual(self.task.task_id, 1)
        self.assertEqual(self.task.title, "Write report")

    def test_new_task_is_open(self):
        """A new task is not completed."""
        self.assertFalse(self.task.completed)

    def test_complete_task_marks_task_as_done(self):
        """complete_task() changes the state of the task."""
        self.manager.complete_task(self.task.task_id)
        self.assertTrue(self.task.completed)

    def test_list_tasks_returns_every_task_in_order(self):
        """The list keeps the order in which we added the tasks."""
        self.manager.add_task("Book room")
        titles = [task.title for task in self.manager.list_tasks()]
        self.assertEqual(titles, ["Write report", "Book room"])

    def test_empty_title_is_rejected(self):
        """An empty title, or only spaces, gives an error and adds nothing."""
        for title in ["", "   "]:
            with self.subTest(title=title):
                with self.assertRaises(ValueError):
                    self.manager.add_task(title)
        self.assertEqual(self.manager.list_tasks(), [self.task])

    def test_get_task_with_unknown_id_raises_task_not_found(self):
        """get_task() gives a clear error when the id doesn't exist."""
        with self.assertRaises(TaskNotFoundError):
            self.manager.get_task(99)

    def test_complete_task_with_unknown_id_raises_task_not_found(self):
        """complete_task() gives the same error as get_task()."""
        with self.assertRaises(TaskNotFoundError):
            self.manager.complete_task(99)

    def test_mark_complete_twice_keeps_task_done(self):
        """Completing a task two times is safe."""
        self.task.mark_complete()
        self.task.mark_complete()
        self.assertTrue(self.task.completed)


class TestNotifications(unittest.TestCase):
    """What happens outside the task list when a task is completed."""

    def test_old_log_and_email_output_is_preserved(self):
        """The user sees exactly the same two lines as in Week 4."""
        manager = TaskManager(
            [PrintNotifier(LogTextExporter()), PrintNotifier(EmailTextExporter())]
        )
        task = manager.add_task("Write report")
        output = io.StringIO()
        with redirect_stdout(output):
            manager.complete_task(task.task_id)
        self.assertEqual(
            output.getvalue(),
            "[LOG] Task completed: Write report\n"
            "[EMAIL] Sending email: task 'Write report' is completed\n",
        )

    def test_new_push_notifier_plugs_in_without_changing_task_manager(self):
        """Open-Closed Principle: a new channel is only a new class."""
        manager = TaskManager()
        push = PushNotifier()
        manager.register_notifier(push)
        task = manager.add_task("Write report")
        manager.complete_task(task.task_id)
        self.assertEqual(push.sent, ["[PUSH] Write report is done"])


if __name__ == "__main__":
    unittest.main()
