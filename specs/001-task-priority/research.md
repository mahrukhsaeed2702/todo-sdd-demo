# Research: Task Priority

**Feature**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Date**: 2026-12-16

The Technical Context has no open NEEDS CLARIFICATION items: the user fixed the stack (argparse,
`tasks.json`, a string `priority` field, everything in `todo.py`). The decisions below settle the
design questions the spec left open.

## R1. How priority is stored

- **Decision**: Each task dict gets an optional string field `"priority"` with one of
  `"high"`, `"medium"`, `"low"` (always lowercase). New tasks always get the field.
- **Rationale**: Requested by the user. Human-readable in `tasks.json`, needs no conversion, and
  adding an optional field is backward compatible (Constitution IV).
- **Alternatives considered**: Integer levels (1/2/3) — less readable for students and in the
  file; an `Enum` class — heavier than needed (Constitution II).

## R2. Reading tasks that have no (or a bad) priority

- **Decision**: One helper, `get_priority(task)`, returns `task.get("priority", "medium")`, and
  returns `"medium"` if the stored value is not one of the three allowed values. All display and
  sorting code reads priority only through this helper.
- **Rationale**: Covers FR-012 and the "bad value in file" edge case in one place. `load_tasks`
  stays unchanged, so old files are loaded exactly as before.
- **Alternatives considered**: Migrating every task in `load_tasks` (adding `"priority":
  "medium"`) — rewrites users' files as a side effect and mixes I/O with logic; rejected. The
  spec's assumption is that an old task only gets a stored priority when the user changes it.

## R3. Validating priority input (case-insensitive, `Error:` style)

- **Decision**: A pure function `parse_priority(value)` lowercases and strips the input and
  returns it if it is in `PRIORITIES = ("high", "medium", "low")`; otherwise it raises
  `ValueError("Priority must be one of: high, medium, low")`. `add_task` and `set_priority` call
  it. `main` already turns `ValueError` into `Error: ...` and exit code 1.
- **Rationale**: Matches the constitution's error convention (`Error: <message>`, exit 1) and
  keeps validation testable without running the CLI (Constitution II, III).
- **Alternatives considered**: argparse `choices=` with `type=str.lower` — short, but errors are
  printed by argparse in a different format with exit code 2, and the rule could only be tested
  through the CLI; rejected.

## R4. CLI shape for setting and changing priority

- **Decision**:
  - Add: `python todo.py add "Pay rent" --priority high` (short form `-p high`), default
    `medium`.
  - Change: new subcommand `python todo.py priority <id> <level>`.
- **Rationale**: An optional flag keeps `add "title"` working exactly as before (FR-013). A
  separate subcommand follows the existing `done <id>` / `delete <id>` pattern students already
  know. Both are single commands (SC-001, SC-003).
- **Alternatives considered**: A positional priority on `add` (`add "title" high`) — ambiguous
  and easy to mix up with the title; an `edit` command with many flags — more than this feature
  needs.

## R5. Sorting the list

- **Decision**: A pure function `sort_by_priority(tasks)` returns a new list sorted by
  `(PRIORITY_ORDER[get_priority(task)], task["id"])`, where
  `PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}`. The `list` command prints
  `format_tasks(sort_by_priority(tasks))`. The saved order in `tasks.json` is not changed.
- **Rationale**: Sorting by id as the second key gives "same priority → added order" (FR-007)
  without relying on list position. Returning a new list keeps the stored data untouched.
- **Alternatives considered**: Sorting inside `format_tasks` — mixes two jobs in one function and
  makes each harder to test; sorting `tasks` in place before saving — changes the user's file
  for a display concern.

## R6. How priority is shown

- **Decision**: Append the priority in parentheses to each line:
  `[ ] 1. Pay rent (high)`. Empty list text stays `No tasks yet.`
- **Rationale**: Plain word, readable in any terminal, smallest change to the current format.
  The existing `test_format_tasks` expectation is updated accordingly.
- **Alternatives considered**: Prefix (`[ ] 1. [high] Pay rent`) — the extra brackets clash with
  the done marker; symbols/colours (`!!!`, ANSI colours) — less clear and not portable.

## R7. Testing approach

- **Decision**: Unit tests for the pure functions (`parse_priority`, `get_priority`, `add_task`,
  `set_priority`, `sort_by_priority`, `format_tasks`) plus a few CLI tests that call
  `todo.main([...])` with `monkeypatch.chdir(tmp_path)` (so the relative `tasks.json` lives in a
  temp folder) and `capsys` to read output. Backward compatibility is tested by writing an
  old-format JSON file (tasks with only `id`, `title`, `done`) and running commands on it.
- **Rationale**: Only pytest, no extra plugins (Constitution I, III). `chdir` is needed because
  `load_tasks`/`save_tasks` bind `DATA_FILE` as a default argument at definition time, so
  patching `todo.DATA_FILE` would not redirect them.
- **Alternatives considered**: Subprocess-based CLI tests — slower and harder for students to
  read.
