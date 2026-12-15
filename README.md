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
python todo.py list
python todo.py done 1
```

## Run the tests

```bash
pip install -r requirements.txt
pytest
```
