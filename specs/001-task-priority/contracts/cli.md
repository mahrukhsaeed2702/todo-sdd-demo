# CLI Contract: Task Priority

The user-facing interface of `todo.py` after this feature. Commands not listed (`done`,
`delete`) are unchanged. Errors are printed to standard output as `Error: <message>` and the
program exits with code 1; success exits with 0 (existing convention).

## `add` (changed: new optional flag)

```text
python todo.py add TITLE [--priority LEVEL | -p LEVEL]
```

- `LEVEL`: `high`, `medium` or `low`, any letter case. Default `medium`.
- Success output: `Added task <id>: <title> (<priority>)`

| Input                                    | Output                               | Exit |
|------------------------------------------|--------------------------------------|------|
| `add "Pay rent" --priority high`         | `Added task 1: Pay rent (high)`      | 0    |
| `add "Buy milk"`                         | `Added task 2: Buy milk (medium)`    | 0    |
| `add "Walk dog" -p LOW`                  | `Added task 3: Walk dog (low)`       | 0    |
| `add "X" --priority urgent`              | `Error: Priority must be one of: high, medium, low` | 1 |
| `add "   "`                              | `Error: Task title cannot be empty`  | 1    |

## `list` (changed: priority shown, sorted, optional filter)

```text
python todo.py list [--priority LEVEL | -p LEVEL]
```

- One line per task: `[<mark>] <id>. <title> (<priority>)`, where `<mark>` is `x` if done,
  else a space.
- Order: high, then medium, then low; within a level, by id ascending. Done tasks are sorted
  the same way.
- Tasks with no stored priority show `(medium)`.
- No tasks: `No tasks yet.`

Example (tasks added in order: low "A", high "B", medium "C", high "D" done):

```text
[ ] 2. B (high)
[x] 4. D (high)
[ ] 3. C (medium)
[ ] 1. A (low)
```

### Filter by priority (FR-016)

- Without `--priority`: all tasks, exactly as above.
- With `--priority LEVEL` (`high`, `medium` or `low`, any letter case): only the tasks whose
  priority is `LEVEL`, in the same line format and order (by id). Done tasks are included.
- Tasks with no stored priority (or an invalid stored value) count as `medium`, so they are shown
  by `--priority medium` only.
- No matching tasks: `No tasks with priority <level>.` (level in lowercase), exit 0.
- `list` never writes `tasks.json`, with or without the option.

Examples use the same four tasks as above (low "A", high "B", medium "C", high "D" done):

| Input                        | Output                                              | Exit |
|------------------------------|-----------------------------------------------------|------|
| `list --priority high`       | `[ ] 2. B (high)` then `[x] 4. D (high)`            | 0    |
| `list -p LOW`                | `[ ] 1. A (low)`                                    | 0    |
| `list --priority medium`     | `[ ] 3. C (medium)`                                 | 0    |
| `list --priority urgent`     | `Error: Priority must be one of: high, medium, low` | 1    |
| `list --priority low` (after `delete 1`) | `No tasks with priority low.`           | 0    |
| `list --priority high` (no tasks file)   | `No tasks with priority high.`          | 0    |

With an old-format file `[{"id": 1, "title": "Old task", "done": false}]`:

| Input                        | Output                         | Exit |
|------------------------------|--------------------------------|------|
| `list --priority medium`     | `[ ] 1. Old task (medium)`     | 0    |
| `list --priority high`       | `No tasks with priority high.` | 0    |

## `priority` (new)

```text
python todo.py priority ID LEVEL
```

- `ID`: task number (integer). `LEVEL`: `high`, `medium` or `low`, any letter case.
- Success output: `Set priority of task <id> to <priority>: <title>`

| Input                 | Output                                              | Exit |
|-----------------------|-----------------------------------------------------|------|
| `priority 1 low`      | `Set priority of task 1 to low: Pay rent`           | 0    |
| `priority 1 High`     | `Set priority of task 1 to high: Pay rent`          | 0    |
| `priority 99 high`    | `Error: No task with id 99`                         | 1    |
| `priority 1 urgent`   | `Error: Priority must be one of: high, medium, low` | 1    |

On any error, `tasks.json` is not written.

## Help

`python todo.py --help` lists the `priority` command; `python todo.py add --help` shows the
`--priority` option with its allowed values and default (FR-015); `python todo.py list --help`
shows the `--priority` filter option with its allowed values (FR-016).

## File contract: `tasks.json`

See [data-model.md](../data-model.md). Files written before this feature MUST load and work
with every command above.
