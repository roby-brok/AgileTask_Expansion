"""Tests for the output formats."""

import csv
import io
import json
import unittest
from contextlib import redirect_stdout

from app.exporters import EmailTextExporter, Exporter, JsonExporter, LogTextExporter
from app.logic import Task, TaskManager
from app.notifiers import PrintNotifier


class CsvExporter(Exporter):
    """A new format written only here. No file in app/ is changed for it."""

    def export(self, task: Task) -> str:
        line = io.StringIO()
        csv.writer(line).writerow([task.task_id, task.title, task.completed])
        return line.getvalue().strip()


class TestExporters(unittest.TestCase):
    """Each exporter turns one task into one line."""

    def setUp(self):
        self.task = Task(1, 'Read "Clean Code"', "Chapters 1, 2")
        self.task.mark_complete()

    def test_text_exporters_write_the_old_lines(self):
        """The text formats are the same as before the polish."""
        self.assertEqual(
            LogTextExporter().export(self.task),
            '[LOG] Task completed: Read "Clean Code"',
        )
        self.assertEqual(
            EmailTextExporter().export(self.task),
            "[EMAIL] Sending email: task 'Read \"Clean Code\"' is completed",
        )

    def test_json_exporter_writes_valid_json_with_every_field(self):
        """Quotes in the title must not break the JSON."""
        self.assertEqual(
            json.loads(JsonExporter().export(self.task)),
            {
                "id": 1,
                "title": 'Read "Clean Code"',
                "description": "Chapters 1, 2",
                "completed": True,
            },
        )

    def test_completed_task_is_printed_as_json(self):
        """The whole path: TaskManager, notifier and JSON exporter together."""
        manager = TaskManager([PrintNotifier(JsonExporter())])
        task = manager.add_task("Write report")
        output = io.StringIO()
        with redirect_stdout(output):
            manager.complete_task(task.task_id)
        self.assertTrue(json.loads(output.getvalue())["completed"])

    def test_new_csv_format_plugs_in_without_changing_the_app(self):
        """Open-Closed Principle: a new format is only a new class."""
        output = io.StringIO()
        with redirect_stdout(output):
            PrintNotifier(CsvExporter()).notify(self.task)
        self.assertEqual(output.getvalue(), '1,"Read ""Clean Code""",True\n')


if __name__ == "__main__":
    unittest.main()
