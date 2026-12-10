# Polish Log

**Module:** SWE6301 Agile Programming, Week 12: Agile Project Polish (Clean Code & SOLID)
**Branch:** `project-polish`

Here we write down what we cleaned in AgileTask, why we did it and how we checked it.

---

## Phase 1: Baseline (SETUP)

We work on our existing project, AgileTask, on a new branch. Before changing anything we installed `pylint` and `pytest` (see `requirements-dev.txt`) and measured the code as it was:

| Check | Command | Result |
|---|---|---|
| Code quality score | `python -m pylint app tests` | **8.38 / 10** |
| Unit tests | `python -m pytest` | 10 passed |

The full report is in `evidence/pylint_before.txt`. It has two kinds of messages:

- **Missing docstrings** (13 messages, `C0114`, `C0115`, `C0116`), all in `tests/test_logic.py`.
- **Too few public methods** (5 messages, `R0903`). Pylint wants at least 2 public methods in every class.

Pylint didn't find any design smell. It checks style, so we have to look for the smells ourselves in Phase 2.

---

## Phase 2: Code Smell Hunt (AUDIT)

We read `app/logic.py` and labelled the smells with a `# SMELL:` comment. In this commit we only added comments, the code does exactly the same as before.

| Smell | Where | Why it is a smell |
|---|---|---|
| **Needless Repetition** | `ConsoleLogNotifier` and `EmailNotifier` | They are the same class written twice: build a sentence, put a `[TAG]` in front, print it. If we want to change how we print, for example to a file, we have to change both and we could forget one. |
| **Opacity** | `EmailNotifier` | The name says "email" but it only prints a line. A new developer would think that the app already sends real emails. |

We made these classes in Week 4, in the spike SP-01. At that time the goal was to get the two prints out of `TaskManager`, so we moved them as they were. This shows that code can still have smells after a refactor.

---

## Phase 3: Single Responsibility Principle (REFACTOR)

**The problem:** each notifier class had two jobs. It decided **what to say** (the sentence about the task) and **how to say it** (print on the screen). So it had two reasons to change: new words, or a new place to send them. Also, `app/logic.py` had the task rules and the output code in the same file.

**What we did:**

| File | One job | Changes only when... |
|---|---|---|
| `app/logic.py` | tasks and their rules | the rules about tasks change |
| `app/messages.py` (new) | the words | we want to say it in a different way |
| `app/notifiers.py` (new) | the channel | we want to send it to a different place |

The `Notifier` interface stays in `logic.py`, because `TaskManager` is the one that needs it. The two notifier classes moved out. Now `logic.py` doesn't print anything and doesn't import the other two files, they import it.

**Check:** all 10 tests are still green. In `tests/test_logic.py` we only changed the import lines, not the tests. The test that checks the exact `[LOG]` and `[EMAIL]` lines passes, so the user sees the same output as before.

**Still open:** the two `# SMELL` comments moved to `notifiers.py` with the classes. We wanted to do one small step at a time, so we leave them for Phase 4.

---

## Phase 4: Open-Closed Principle (UPDATE)

**New requirement:** the customer wants the completed tasks in JSON too, so another program can read them.

**Why the old design was Rigid:** after Phase 3 each notifier called one fixed function (`log_line` or `email_line`). To add JSON we had two options, and both were bad: an `if format == "json"` inside the notifier, that grows with every new format, or a third copy of the same class.

In Phase 3 we used simple functions on purpose, because we only had text. JSON is the "first bullet" from the lecture: the change really came, so now the abstraction is worth it.

**What we did:**

- `app/exporters.py` (new) has an abstract class `Exporter` with one method, `export(task)`. `LogTextExporter`, `EmailTextExporter` and `JsonExporter` are the three formats. `messages.py` is gone, its two lines moved here.
- `PrintNotifier` takes any `Exporter` and prints what it returns. It replaces `ConsoleLogNotifier` and `EmailNotifier`, so both smells from Phase 2 are fixed:
  - **Needless Repetition:** one class instead of two copies.
  - **Opacity:** the name now says what the class does, it prints.

```python
TaskManager([PrintNotifier(LogTextExporter())])   # [LOG] Task completed: Write report
TaskManager([PrintNotifier(JsonExporter())])      # {"id": 1, "title": "Write report", "description": "", "completed": true}
```

**Check:**

- We wrote the new tests first. They failed with `No module named 'app.exporters'`, then we wrote the code and they passed. Now we have 14 tests, all green.
- The test for the old `[LOG]` and `[EMAIL]` lines still expects exactly the same text.
- `test_new_csv_format_plugs_in_without_changing_the_app` adds a CSV format only inside the test file. No file in `app/` changed for it, so the design is really open for extension and closed for modification.

**Boy Scout Rule:** we also cleaned `tests/test_logic.py`, because we had to open it anyway. The same task was created again in almost every test, so now `setUp` does it once. Every test has a short docstring.

**Trade-off:** `ConsoleLogNotifier` and `EmailNotifier` don't exist any more, so code that uses them has to change. Today only our tests use them. The decision is in `docs/RATIONALE.md` (RD-004).
