# To-Do App: SDLC vs SDD Demo

A very small Python to-do app. We use it to show how the same kind of change
is made in two ways:

1. **Normal SDLC way:** the developer writes the code by hand.
2. **SDD way:** the developer writes a spec, and Claude Code (with GitHub Spec Kit) writes the code.

Both ways use the same Git steps: **checkout a branch → make the change → open a Pull Request → a friend reviews and approves → merge.**

The full step-by-step instructions are in **[DEMO_GUIDE.md](DEMO_GUIDE.md)**.

## Run the app

```bash
python todo.py add "Buy milk"
python todo.py add "Pay rent" --priority high
python todo.py list
python todo.py list --priority high
python todo.py done 1
python todo.py priority 1 low
python todo.py delete 1
```

Each task has a priority: `high`, `medium` or `low` (default `medium`, short option `-p`).
`list` shows high-priority tasks first, then medium, then low, and `list --priority <level>`
shows only the tasks of that level. Tasks saved before priorities existed count as medium.

## Run the tests

```bash
pip install -r requirements.txt
pytest
```
