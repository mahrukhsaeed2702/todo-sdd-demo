---

description: "Task list for the Task Priority feature"
---

# Tasks: Task Priority

**Input**: Design documents from `/specs/001-task-priority/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/cli.md, quickstart.md

**Tests**: Included. Constitution Principle III requires pytest tests (normal case + at least
one error case) for every new feature. Within each story, write the tests first and check that
they FAIL before implementing.

**Organization**: Tasks are grouped by user story so each story can be built and checked on its
own.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1–US4 from spec.md)
- Include exact file paths in descriptions

## Path Conventions

Single-module project at the repository root (see plan.md "Project Structure"):
`todo.py` (all app code), `test_todo.py` (all tests), `README.md`. No new files or folders.

CLI tests call `todo.main([...])` after `monkeypatch.chdir(tmp_path)` and read output with
`capsys` (research.md R7). Patching `todo.DATA_FILE` does not work because `load_tasks` /
`save_tasks` bind it as a default argument.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm a clean starting point. No new dependencies or files are needed.

- [X] T001 Run `pytest` on branch `001-task-priority` and confirm all existing tests in test_todo.py pass before any change

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Priority constants and the two helpers every story uses: input validation and
reading a task's priority (with the old-file default).

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Write failing tests for `parse_priority` in test_todo.py: returns `"high"`, `"medium"`, `"low"` for those inputs; accepts mixed case and spaces (`"High"` → `"high"`, `" LOW "` → `"low"`); raises `ValueError` with message `Priority must be one of: high, medium, low` for `"urgent"` and `""`
- [X] T003 Write failing tests for `get_priority` in test_todo.py: returns the stored value for a task with `"priority": "low"`; returns `"medium"` for a task with no `priority` key; returns `"medium"` for a task whose stored value is `"urgent"`
- [X] T004 [P] Add module constants `PRIORITIES`, `DEFAULT_PRIORITY` and `PRIORITY_ORDER` near `DATA_FILE` in todo.py, as listed in data-model.md "Constants" and the data-model.md Priority value set
- [X] T005 Implement `parse_priority(value)` with a docstring in todo.py, enforcing the input validation rules for data-model.md `Task.priority` (research.md R3); it must raise `ValueError`, not exit
- [X] T006 Implement `get_priority(task)` with a docstring in todo.py, applying the read rule for data-model.md `Task.priority` (missing or invalid → `DEFAULT_PRIORITY`; research.md R2)

**Checkpoint**: `pytest` passes (old tests + T002, T003). User story work can begin.

---

## Phase 3: User Story 1 - Add a task with a priority (Priority: P1) 🎯 MVP

**Goal**: `add` accepts an optional `--priority/-p` (default medium) and saves it on the task.

**Independent Test**: Add one task with `--priority high` and one without; `tasks.json` shows
`"priority": "high"` and `"priority": "medium"`. An invalid level prints the error, exits 1 and
adds nothing.

### Tests for User Story 1 ⚠️

> Write these tests FIRST and check that they FAIL before implementation.

- [X] T007 [US1] Write failing tests for `add_task` in test_todo.py: no priority → task has `"priority": "medium"`; `priority="high"` → `"high"`; `priority="LOW"` → `"low"`; `priority="urgent"` raises `ValueError` and the task list stays empty; existing `test_add_task_gives_increasing_ids` still passes unchanged
- [X] T008 [US1] Write failing CLI tests for `add` in test_todo.py, using the rows of the `add` table in contracts/cli.md: `add "Pay rent" --priority high` prints `Added task 1: Pay rent (high)` and returns 0; `add "Buy milk"` prints `(medium)`; `add "Walk dog" -p LOW` prints `(low)`; `add "X" --priority urgent` prints `Error: Priority must be one of: high, medium, low`, returns 1, and leaves no new task in tasks.json
- [X] T009 [US1] Write a failing CLI test in test_todo.py that writes an old-format tasks.json (`[{"id": 1, "title": "Old", "done": false}]`) into `tmp_path`, runs `add "New" --priority high`, and checks that the new task gets id 2 and the old task is saved unchanged (still no `priority` key)

### Implementation for User Story 1

- [X] T010 [US1] Extend `add_task(tasks, title, priority=DEFAULT_PRIORITY)` in todo.py: keep the existing empty-title check, validate with `parse_priority` before appending, and store the result as data-model.md `Task.priority`; existing callers that pass only `title` must keep working
- [X] T011 [US1] In `main()` in todo.py, add `--priority`/`-p` to the `add` subparser (default `medium`, help text naming high/medium/low and the default; no argparse `choices`, see research.md R4/R3), pass it to `add_task`, and change the success message to `Added task <id>: <title> (<priority>)` per contracts/cli.md

**Checkpoint**: `pytest` passes; User Story 1 works on its own (quickstart.md step 3).

---

## Phase 4: User Story 2 - See tasks ordered by priority (Priority: P2)

**Goal**: `list` shows `(<priority>)` on every line, ordered high → medium → low, ties by id.

**Independent Test**: With tasks added as low "A", high "B", medium "C", high "D" (done),
`list` prints exactly the example in contracts/cli.md `list` section.

### Tests for User Story 2 ⚠️

- [X] T012 [US2] Write failing tests for `sort_by_priority` in test_todo.py: low "A", high "B", medium "C" → B, C, A; two tasks with equal priority stay in id order; a done high task comes before an open low task; a task with no `priority` key sorts as medium; the input list's own order is not changed
- [X] T013 [US2] Update `test_format_tasks` in test_todo.py to expect `"[ ] 1. Buy milk (medium)\n[x] 2. Call Ali (medium)"`, and add a failing test that `format_tasks` shows `(high)` / `(low)` and shows `(medium)` for a task with no `priority` key; keep `test_format_empty` (`No tasks yet.`) unchanged
- [X] T014 [US2] Write a failing CLI test in test_todo.py that builds the four tasks from the contracts/cli.md `list` example (using `add` with `--priority` and `done`), runs `list`, and checks the printed lines match that example exactly

### Implementation for User Story 2

- [X] T015 [US2] Implement `sort_by_priority(tasks)` with a docstring in todo.py: return a new list sorted by rank from the data-model.md Priority value set (via `get_priority`), then by data-model.md `Task.id` (research.md R5)
- [X] T016 [US2] Update `format_tasks` in todo.py to append ` (<priority>)` to each line using `get_priority` (research.md R6); do not sort inside this function
- [X] T017 [US2] Change the `list` branch of `main()` in todo.py to print `format_tasks(sort_by_priority(tasks))`; it must not call `save_tasks`

**Checkpoint**: `pytest` passes; User Stories 1 and 2 both work (quickstart.md step 4).

---

## Phase 5: User Story 3 - Change a task's priority (Priority: P3)

**Goal**: New command `priority <id> <level>` changes one task's priority.

**Independent Test**: Add a task, run `priority 1 low`, then `list`: the task shows `(low)` in
the low group and tasks.json has `"priority": "low"`. Unknown id or invalid level prints an
error, exits 1 and leaves tasks.json unchanged.

### Tests for User Story 3 ⚠️

- [X] T018 [US3] Write failing tests for `set_priority` in test_todo.py: changes priority and returns the task; id, title and done are unchanged; works on a done task (stays done); setting the same value succeeds; `"High"` is stored as `"high"`; unknown id 99 raises `ValueError` with message `No task with id 99`; `"urgent"` raises `ValueError` and the task's priority is unchanged
- [X] T019 [US3] Write failing CLI tests for `priority` in test_todo.py, using the rows of the `priority` table in contracts/cli.md: `priority 1 low` prints `Set priority of task 1 to low: Pay rent`, returns 0 and updates tasks.json; `priority 99 high` and `priority 1 urgent` each print the listed error, return 1, and leave the tasks.json text exactly as it was before the command

### Implementation for User Story 3

- [X] T020 [US3] Implement `set_priority(tasks, task_id, priority)` with a docstring in todo.py: validate with `parse_priority` first, then find the task (same loop style and `No task with id {task_id}` error as `complete_task`); change only data-model.md `Task.priority`, leaving data-model.md `Task.id`, `Task.title` and `Task.done` untouched (FR-014)
- [X] T021 [US3] In `main()` in todo.py, add a `priority` subparser (`id` as int, `level` as text, with help text), and a branch that calls `set_priority`, then `save_tasks`, then prints `Set priority of task <id> to <priority>: <title>` per contracts/cli.md

**Checkpoint**: `pytest` passes; User Stories 1–3 all work (quickstart.md step 5).

---

## Phase 6: User Story 4 - Old task lists keep working (Priority: P1)

**Goal**: Prove that a tasks.json written before this feature works with every command
(Constitution IV). The foundational `get_priority` default and the US1 test T009 already cover
part of this. This phase adds the full acceptance scenarios, which use `list` (US2) and
`priority` (US3), so it comes after them even though it is P1.

**Independent Test**: Start from an old-format tasks.json and run list, add, done, delete and
priority: every command works and old tasks show as `(medium)`.

### Tests for User Story 4 ⚠️

- [X] T022 [US4] Add an `old_tasks_file` pytest fixture in test_todo.py that does `monkeypatch.chdir(tmp_path)` and writes an old-format tasks.json (two tasks with only `id`, `title`, `done`, one of them done), then tests for spec.md User Story 4 scenarios 1–4: `list` shows both as `(medium)` and returns 0; `add "Urgent" --priority high` then `list` shows the new task first; `done` and `delete` on an old task print the same messages as before this feature; `priority 1 low` saves `"low"` and `list` shows task 1 below the medium task
- [X] T023 [US4] Write a test in test_todo.py that `load_tasks` followed by `save_tasks` on an old-format file does not add a `priority` key to any task (no silent migration; research.md R2, data-model.md `Task.priority` read rule)

### Implementation for User Story 4

- [X] T024 [US4] Run `pytest`; fix in todo.py anything T022/T023 reveal, and confirm with `git diff todo.py` that `load_tasks`, `save_tasks`, `complete_task` and `delete_task` are unchanged and that data-model.md `Task.id`, `Task.title`, `Task.done` are not renamed, removed or retyped

**Checkpoint**: All four user stories work; old files are fully supported.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, readability and final checks.

- [X] T025 [P] Update the "Run the app" section of README.md with `python todo.py add "Pay rent" --priority high`, `python todo.py priority 1 low`, and one sentence that `list` sorts by priority and tasks without a priority count as medium (FR-015, constitution Development Workflow)
- [X] T026 Update the module docstring "Usage" block at the top of todo.py with the `--priority` option and the `priority` command
- [X] T027 Readability pass on todo.py: every new function has a docstring, no new imports, no classes or Enum, logic functions do no file I/O (Constitution I and II)
- [X] T028 Run `pytest` from the repository root and confirm every test in test_todo.py passes
- [X] T029 Follow quickstart.md steps 1–6 (back up tasks.json first, restore it afterwards) and confirm each output, including `--help` (FR-015), matches contracts/cli.md

---

## Phase 8: Filter the list by priority (FR-016, extends User Story 2)

**Purpose**: Spec change after review: `list --priority <level>` shows only the tasks of one
priority. Phases 1–7 are already implemented and committed; this phase builds only on them.
Design: plan.md "FR-016 design decisions"; behaviour: the `list` section of contracts/cli.md.

**Goal**: `list --priority high` (or `-p high`, any letter case) prints only high-priority tasks,
in the same format and id order as `list`. `list` without the option is unchanged. An invalid
level prints `Error: Priority must be one of: high, medium, low` and exits 1.

**Independent Test**: With tasks of all three priorities (and one old task without a priority),
`list --priority high` shows only the high tasks, `list --priority medium` includes the old task,
`list --priority urgent` exits 1 with the error, and `list` still shows everything.

### Tests for FR-016 ⚠️

> Write these tests FIRST and check that they FAIL before implementation.

- [X] T030 [US2] Write failing tests for `filter_by_priority` in test_todo.py: `"high"` returns only the high tasks, in input order; `"HIGH"` and `" high "` work the same; a task with no `priority` key and a task with stored value `"urgent"` are both returned for `"medium"` and not for `"high"`/`"low"`; done tasks are included; a level with no matching tasks returns `[]`; `"urgent"` raises `ValueError` with message `Priority must be one of: high, medium, low`; the input list is not changed
- [X] T031 [US2] Write failing CLI tests for `list --priority` in test_todo.py, using the rows of the "Filter by priority" table in contracts/cli.md (`monkeypatch.chdir(tmp_path)` + `capsys`): `list --priority high` prints only the high lines in id order and returns 0; `list -p LOW` works; `list --priority medium` on an old-format tasks.json shows the old tasks as `(medium)`; `list --priority low` with no low tasks prints `No tasks with priority low.` and returns 0; `list --priority urgent` prints the priority error, returns 1, and leaves the tasks.json text unchanged; `list` with no tasks file and `--priority high` prints `No tasks with priority high.`. The existing `test_cli_list_sorted_by_priority` must keep passing unchanged (FR-016: no option = all tasks)

### Implementation for FR-016

- [X] T032 [US2] Implement `filter_by_priority(tasks, priority)` with a docstring in todo.py, placed next to `sort_by_priority`: validate `priority` with `parse_priority`, then return a new list of the tasks whose `get_priority(task)` equals it (read rule for data-model.md `Task.priority`: missing or invalid stored value counts as medium); no file I/O, no sorting inside
- [X] T033 [US2] In `main()` in todo.py, give the `list` subparser an optional `--priority`/`-p` (default `None`, help text `show only tasks with this priority: high, medium or low`; no argparse `choices`, same reason as research.md R3). In the `list` branch: with no option, print exactly as now; with the option, filter with `filter_by_priority`, then `sort_by_priority`, then `format_tasks`, and if nothing matches print `No tasks with priority <level>.` (lowercase level). The `list` branch must never call `save_tasks`; an invalid level reaches the existing `except ValueError` and returns 1

**Checkpoint**: `pytest` passes, including all 49 earlier tests; `list` without the option is unchanged.

### Polish for FR-016

- [X] T034 [P] Add `python todo.py list --priority high` to the "Run the app" examples in README.md, and extend the priority sentence to say that `list --priority <level>` shows only that level (FR-015, constitution Development Workflow)
- [X] T035 Add `python todo.py list --priority high` to the module docstring "Usage" block at the top of todo.py
- [X] T036 Readability pass on the FR-016 changes in todo.py: `filter_by_priority` has a docstring, no new imports, no classes, no file I/O in the logic function, and the `list` branch of `main()` stays short and easy to follow (Constitution I and II)
- [X] T037 Run `pytest` from the repository root and confirm every test in test_todo.py passes
- [X] T038 In a scratch folder (not the real tasks.json), run each row of the "Filter by priority" table in contracts/cli.md with `python <repo>/todo.py ...` and confirm the output and exit code match; also check that `python todo.py list --help` shows the `--priority` option

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: Depends on Setup; BLOCKS all user stories
- **US1 (Phase 3)**: Depends on Foundational
- **US2 (Phase 4)**: Depends on Foundational. Its CLI test T014 uses `add --priority` from US1
- **US3 (Phase 5)**: Depends on Foundational. The `priority` command is independent of US1/US2; its CLI tests set up tasks with `add`
- **US4 (Phase 6)**: Depends on US1, US2 and US3 (its scenarios use `add --priority`, `list` and `priority`)
- **Polish (Phase 7)**: Depends on all stories
- **FR-016 filter (Phase 8)**: Depends on Foundational (`parse_priority`, `get_priority`) and US2
  (`sort_by_priority`, `format_tasks`, the `list` branch). All of these are already done, so
  Phase 8 can start now. T030–T031 (tests) → T032 (`filter_by_priority`) → T033 (`main()` wiring)
  → T035–T038; T034 (README) can be done at any time

### User Story Dependencies

```text
Setup → Foundational ─┬─> US1 (add) ──┬─> US2 (list) ──┐
                      │               │                 ├─> US4 (old files) → Polish
                      └─> US3 (priority command) ───────┘

US2 (list) ──> Phase 8: list --priority filter (FR-016)
```

### Within Each User Story

- Tests first, and they must FAIL before implementation (Constitution III)
- Pure logic function (`add_task` / `sort_by_priority` / `set_priority`) before the `main()` wiring
- Run `pytest` at each checkpoint before moving on

### Parallel Opportunities

Almost all work is in two files (todo.py, test_todo.py), so there are few safe parallel tasks:

- T004 (constants in todo.py) can be done alongside T002/T003 (tests in test_todo.py)
- T025 (README.md) can be done at any time after the plan, alongside any code task
- After Foundational, US3's `set_priority` (T018, T020) does not depend on US1/US2 code, but it
  edits the same two files, so it is best done in sequence by one person
- Phase 8: T034 (README.md) can be done alongside T030–T033; everything else in Phase 8 edits
  todo.py or test_todo.py and runs in order

---

## Parallel Example: Foundational + Docs

```bash
# These touch different files and have no dependencies on each other:
Task: "T002/T003 Write failing parse_priority/get_priority tests in test_todo.py"
Task: "T004 Add PRIORITIES, DEFAULT_PRIORITY, PRIORITY_ORDER constants in todo.py"
Task: "T025 Update README.md usage with --priority and the priority command"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Phase 1: Setup → Phase 2: Foundational
2. Phase 3: User Story 1 (add with priority, old files still load thanks to `get_priority`)
3. **STOP and VALIDATE**: `pytest` + quickstart.md step 3

### Incremental Delivery

1. Setup + Foundational → helpers ready
2. US1 → tasks can be given a priority (MVP)
3. US2 → list shows and sorts by priority
4. US3 → priority can be changed
5. US4 → full backward-compatibility proof
6. Polish → README, docstrings, quickstart run, then open the Pull Request
7. Phase 8 (spec change, FR-016) → `list --priority` filter, tests, README; commit on the same
   branch so it is part of the same Pull Request

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps each task to a user story in spec.md
- Commit after each phase checkpoint (for example `Add task priority: US1 add --priority`)
- Do not hand-edit the real tasks.json in tests; always use `tmp_path`
