"""A simple command-line to-do app.

Demo project for comparing the normal SDLC way and the SDD way
of adding a feature.

Usage:
    python todo.py add "Buy milk"
    python todo.py list
    python todo.py done 1
"""
import argparse
import json
from pathlib import Path

DATA_FILE = Path("tasks.json")


def load_tasks(path=DATA_FILE):
    """Read tasks from the JSON file. Returns an empty list if there is no file yet."""
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save_tasks(tasks, path=DATA_FILE):
    """Write tasks to the JSON file."""
    path.write_text(json.dumps(tasks, indent=2), encoding="utf-8")


def add_task(tasks, title):
    """Add a new task and return it."""
    title = title.strip()
    if not title:
        raise ValueError("Task title cannot be empty")
    next_id = max((t["id"] for t in tasks), default=0) + 1
    task = {"id": next_id, "title": title, "done": False}
    tasks.append(task)
    return task


def complete_task(tasks, task_id):
    """Mark a task as done and return it."""
    for task in tasks:
        if task["id"] == task_id:
            task["done"] = True
            return task
    raise ValueError(f"No task with id {task_id}")

def delete_task(tasks, task_id):
    """Remove a task and return it."""
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            return task
    raise ValueError(f"No task with id {task_id}")

def format_tasks(tasks):
    """Turn the list of tasks into text for printing."""
    if not tasks:
        return "No tasks yet."
    lines = []
    for task in tasks:
        mark = "x" if task["done"] else " "
        lines.append(f"[{mark}] {task['id']}. {task['title']}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Simple to-do app")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new task")
    p_add.add_argument("title", help="What you need to do")

    sub.add_parser("list", help="Show all tasks")

    p_done = sub.add_parser("done", help="Mark a task as done")
    p_done.add_argument("id", type=int, help="Task number")
    p_delete = sub.add_parser("delete", help="Delete a task")
    p_delete.add_argument("id", type=int, help="Task number")
    args = parser.parse_args(argv)
    tasks = load_tasks()

    try:
        if args.command == "add":
            task = add_task(tasks, args.title)
            save_tasks(tasks)
            print(f"Added task {task['id']}: {task['title']}")
        elif args.command == "list":
            print(format_tasks(tasks))
        elif args.command == "done":
            task = complete_task(tasks, args.id)
            save_tasks(tasks)
            print(f"Completed task {task['id']}: {task['title']}")
        elif args.command == "delete":
            task = delete_task(tasks, args.id)
            save_tasks(tasks)
            print(f"Deleted task {task['id']}: {task['title']}")
            print(f"{len(tasks)} task(s) left")
    except ValueError as error:
        print(f"Error: {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
