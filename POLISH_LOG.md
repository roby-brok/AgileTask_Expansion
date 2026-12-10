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

---

## Before and After

Same command (`python -m pylint app tests`), same pylint version, default settings both times.

| | Before | After |
|---|---|---|
| Pylint score | **8.38 / 10** | **9.43 / 10** |
| Missing docstrings (`C0114`, `C0115`, `C0116`) | 13 | 0 |
| Too few public methods (`R0903`) | 5 | 9 |
| Unit tests | 10 passed | 14 passed |

Full reports: `evidence/pylint_before.txt` and `evidence/pylint_after.txt`.

Two things we noticed:

- **The score doesn't measure the design.** After the SRP refactor alone it only went from 8.38 to 8.49. Most of the improvement comes from the docstrings. The smells we fixed were never in the report, so a good score doesn't mean a good design.
- **The 9 messages left are there on purpose.** Pylint wants at least 2 public methods in a class, but `Exporter` and `Notifier` need only one. If we added a method that nobody uses just to get 10/10, we would create Needless Complexity. We could also switch the rule off, but then the before and after scores would not be comparable.

---

## Phase 5: Reflection (REFLECT)

### 1. How does applying SRP reduce the "Design Smell" of Fragility in your system?

Fragility means that you change one thing and something else breaks, often in a place that has nothing to do with it. This happens when one class has many jobs, because all the jobs share the same code.

In AgileTask the notifiers had the words and the channel together, and they were in the same file as the task rules. To change one word in the log message we had to open the file that also decides when a task is completed. Now each job has its own file. If we change the JSON format we only touch `JsonExporter`, so we can't break the text lines, the printing or `TaskManager` by mistake. And if something breaks, we know where to look, because the test that fails points to one small class.

SRP doesn't remove the risk completely. The parts still work together, so we still need a test for the whole path, like `test_completed_task_is_printed_as_json`.

### 2. Robert Martin argues that "The source code is the most important expression of the design". Why is this more true in Agile than in Waterfall?

In Waterfall the design is done before the code, in big documents and diagrams. People treat the document as the real design, and the code should only follow it. But when the code changes, the document often stays the same, and after a few months it describes a system that doesn't exist any more.

In Agile we don't have a big design at the start. The design grows in every iteration, and the place where it grows is the code. We saw it in this activity: nobody planned an `Exporter` class in Week 4. It came out when the JSON requirement arrived, and the only place where you can see it exactly as it is now is `app/exporters.py`. The tests help too, because they show how the classes should be used and they fail if they are not true any more.

This is also why clean code is so important in Agile. If the code is the design, then unclear code is an unclear design. We still keep a short `docs/RATIONALE.md`, because the code shows what we did but not why.

### 3. How does the Boy Scout Rule help a team avoid a "Big Bang" cleanup at the end of a project?

The Boy Scout Rule says to leave the code cleaner than you found it. The cleaning is done in small pieces, every time we open a file, so the mess never gets big.

Without it, the small problems stay there and new code is built on top of them. At the end the team needs a "Big Bang" cleanup: weeks of work with no new features, big changes everywhere and a high risk of breaking things. Usually there is no time before the deadline, so it never happens.

Our example is small but real. The duplicated notifiers were there since Week 4. We fixed them when we had to open that code for JSON, and it was quick because there were only two copies. With ten channels it would be a much bigger job. The tests are what make this possible: we could clean without fear, because they were green after every step. In our opinion this is how a team keeps a sustainable pace, the cost of cleaning is paid a little every day and not all together at the end.
