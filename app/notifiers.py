"""AgileTask: the channels that tell the user when a task is completed."""

from app.logic import Notifier, Task
from app.messages import email_line, log_line


# SMELL: Needless Repetition - ConsoleLogNotifier and EmailNotifier are still the
# same class written twice. Only the line they print is different.
class ConsoleLogNotifier(Notifier):
    """Prints the [LOG] line."""

    def notify(self, task: Task) -> None:
        print(log_line(task))


# SMELL: Opacity - the name says "email", but this class never sends an email. It
# only prints a line on the screen, and you have to read the body to find out.
class EmailNotifier(Notifier):
    """Prints the [EMAIL] line."""

    def notify(self, task: Task) -> None:
        print(email_line(task))
