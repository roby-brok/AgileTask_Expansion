"""AgileTask: the channels that tell the user when a task is completed."""

from app.exporters import Exporter
from app.logic import Notifier, Task


class PrintNotifier(Notifier):
    """Prints a completed task on the screen. The exporter chooses the format."""

    def __init__(self, exporter: Exporter) -> None:
        self._exporter = exporter

    def notify(self, task: Task) -> None:
        print(self._exporter.export(task))
