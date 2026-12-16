# Quickstart: Validate Task Priority

How to check the feature works end to end. Expected outputs are defined in
[contracts/cli.md](./contracts/cli.md); the file format in [data-model.md](./data-model.md).

## Prerequisites

- Python 3 and `pip install -r requirements.txt` (pytest only).
- Run everything from the repository root on branch `001-task-priority`.
- Back up your own task list first: `cp tasks.json tasks.json.bak`
  (restore afterwards with `mv tasks.json.bak tasks.json`).

## 1. Automated tests

```bash
pytest
```

Expected: all tests pass, including the new priority tests and the old-format `tasks.json` test.

## 2. Old task list still works (User Story 4)

```bash
printf '[{"id": 1, "title": "Old task", "done": false}]' > tasks.json
python todo.py list
```

Expected: `[ ] 1. Old task (medium)` — no error.

## 3. Add with and without a priority (User Story 1)

```bash
python todo.py add "Pay rent" --priority high
python todo.py add "Walk dog" -p LOW
python todo.py add "Buy milk"
python todo.py add "Bad" --priority urgent; echo "exit=$?"
```

Expected: tasks 2–4 added with `(high)`, `(low)`, `(medium)`; the last command prints the
priority error and `exit=1`, and no task 5 is created.

## 4. List is sorted by priority (User Story 2)

```bash
python todo.py done 2
python todo.py list
```

Expected order: task 2 (high, done), then tasks 1 and 4 (medium, by number), then task 3 (low).

## 5. Change a priority (User Story 3)

```bash
python todo.py priority 1 low
python todo.py priority 99 high; echo "exit=$?"
python todo.py list
cat tasks.json
```

Expected: confirmation for task 1; error and `exit=1` for task 99; task 1 has moved into the
low group, listed just before task 3 (same level, lower number first); in `tasks.json`, task 1
now has `"priority": "low"`.

## 6. Help text

```bash
python todo.py --help
python todo.py add --help
```

Expected: `priority` command and `--priority` option are listed.

## Cleanup

```bash
mv tasks.json.bak tasks.json
```
