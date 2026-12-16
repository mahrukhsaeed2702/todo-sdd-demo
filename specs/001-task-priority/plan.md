# Implementation Plan: Task Priority

**Branch**: `001-task-priority` | **Date**: 2026-12-16 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Let users give each task a priority (high, medium, low; default medium), show it in `list`
sorted high → medium → low, and change it with a new `priority <id> <level>` command. Priority is
stored as an optional lowercase string field `"priority"` on each task in the existing
`tasks.json`; tasks without it are read as medium, so old files keep working unchanged. All code
stays in `todo.py` using `argparse`; tests go in `test_todo.py`. See [research.md](./research.md)
for the decisions.

## Technical Context

**Language/Version**: Python 3 (developed on 3.12; no features newer than 3.8 used)

**Primary Dependencies**: Python standard library only (`argparse`, `json`, `pathlib`)

**Storage**: Existing `tasks.json` (JSON list of task objects) — one new optional field

**Testing**: pytest (unit tests on pure functions + CLI tests via `main()` with `tmp_path`)

**Target Platform**: Any OS with Python 3 (command line)

**Project Type**: Single-file CLI application

**Performance Goals**: N/A — personal task lists of tens to hundreds of tasks; instant

**Constraints**: Old `tasks.json` files MUST work unchanged; code readable by students;
errors as `Error: <message>` with exit code 1

**Scale/Scope**: ~5 new/changed functions in `todo.py`, 1 new subcommand, 1 new option,
~12 new tests

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Constitution v1.0.0.

| Principle | Gate | Pre-design | Post-design |
|-----------|------|------------|-------------|
| I. Standard Library Only | No new imports beyond stdlib; pytest only in tests | PASS | PASS — uses `argparse`/`json` only; no `requirements.txt` change |
| II. Simple, Readable Code | Small documented functions, plain dicts/tuples, single module, logic separate from I/O | PASS | PASS — new pure functions `parse_priority`, `get_priority`, `set_priority`, `sort_by_priority`; no classes/Enum; `load_tasks`/`save_tasks` unchanged |
| III. Every Feature Has pytest Tests | Normal + error case per behaviour | PASS | PASS — test list in Phase 1 design below covers every FR and error path |
| IV. Backward-Compatible tasks.json | No renamed/removed fields; new field optional with default; old-format test | PASS | PASS — `priority` optional, missing → medium via `get_priority`; dedicated old-format tests |
| Tech constraints: errors `Error:` + exit 1 | Invalid input handled like existing errors | PASS | PASS — validation raises `ValueError`, caught by `main` (argparse `choices` deliberately not used, see research R3) |
| Workflow: README updated for new command | README documents `priority` and `--priority` | PASS | PASS — included in source changes below |

No violations. Complexity Tracking not needed.

## Phase 1 Design Summary

Artifacts: [data-model.md](./data-model.md), [contracts/cli.md](./contracts/cli.md),
[quickstart.md](./quickstart.md).

Changes in `todo.py` (signatures only; bodies are written in the implementation phase):

| Item | Change |
|------|--------|
| `PRIORITIES`, `DEFAULT_PRIORITY`, `PRIORITY_ORDER` | New module constants |
| `parse_priority(value)` | New. Lowercase/strip; return value or raise `ValueError` |
| `get_priority(task)` | New. Stored priority, or `"medium"` if missing/invalid |
| `add_task(tasks, title, priority=DEFAULT_PRIORITY)` | Gains optional `priority`; validates it; stores `"priority"`. Existing calls unchanged |
| `set_priority(tasks, task_id, priority)` | New. Validates, updates, returns task; `ValueError` for unknown id |
| `sort_by_priority(tasks)` | New. Returns new list sorted by (rank, id) |
| `format_tasks(tasks)` | Appends ` (<priority>)` to each line via `get_priority` |
| `main(argv)` | `add` gets `--priority/-p`; new `priority` subparser; `list` prints sorted tasks; `add` message includes priority |
| `load_tasks`, `save_tasks`, `complete_task`, `delete_task` | Unchanged |

Planned tests in `test_todo.py`:

- `parse_priority`: accepts each level, mixed case; rejects `"urgent"` and `""`.
- `add_task`: default is medium; explicit priority stored; invalid priority raises and adds nothing.
- `get_priority`: missing → medium; invalid stored value → medium.
- `set_priority`: changes value only (id/title/done unchanged); works on done task; unknown id raises; invalid level raises and leaves task unchanged.
- `sort_by_priority`: high → medium → low; ties by id; done tasks included; input list not reordered.
- `format_tasks`: update existing expectation to include ` (medium)` etc.
- Backward compatibility: load an old-format file (no `priority`), then list, add, done, delete and `priority` all work; old tasks shown as medium.
- CLI (`main`): `add --priority high`, `priority 1 low`, `priority 99 high` returns 1 and does not modify the file.

## Project Structure

### Documentation (this feature)

```text
specs/001-task-priority/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   └── cli.md           # Phase 1 output: commands, options, output, exit codes
├── checklists/
│   └── requirements.md  # Spec quality checklist (from /speckit-specify)
└── tasks.md             # Phase 2 output (/speckit-tasks - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
todo.py          # All app code: new constants + priority functions, updated add/list, new `priority` command
test_todo.py     # All tests: new priority, sorting, CLI and backward-compatibility tests
README.md        # Usage section: `add --priority`, `priority <id> <level>`
tasks.json       # User data file (format extended with optional "priority"; not edited by hand)
```

**Structure Decision**: Keep the existing single-module layout (`todo.py` + `test_todo.py` at the
repository root), as requested and as required by Constitution Principle II. No new files or
folders in the source tree.

## Complexity Tracking

No constitution violations; nothing to justify.
