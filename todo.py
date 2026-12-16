"""A simple command-line to-do app.

Demo project for comparing the normal SDLC way and the SDD way
of adding a feature.

Usage:
    python todo.py add "Buy milk"
    python todo.py add "Pay rent" --priority high
    python todo.py list
    python todo.py list --priority high
    python todo.py done 1
    python todo.py priority 1 low
    python todo.py delete 1
"""
import argparse
import json
from pathlib import Path

DATA_FILE = Path("tasks.json")

PRIORITIES = ("high", "medium", "low")
DEFAULT_PRIORITY = "medium"
# Used to sort the list: smaller number = shown first.
PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}


def load_tasks(path=DATA_FILE):
    """Read tasks from the JSON file. Returns an empty list if there is no file yet."""
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save_tasks(tasks, path=DATA_FILE):
    """Write tasks to the JSON file."""
    path.write_text(json.dumps(tasks, indent=2), encoding="utf-8")


def parse_priority(value):
    """Check a priority typed by the user and return it in lowercase.

    Raises ValueError if it is not high, medium or low.
    """
    priority = value.strip().lower()
    if priority not in PRIORITIES:
        raise ValueError("Priority must be one of: high, medium, low")
    return priority


def get_priority(task):
    """Return a task's priority. Old tasks without one (or with a bad one) count as medium."""
    priority = task.get("priority", DEFAULT_PRIORITY)
    if priority not in PRIORITIES:
        return DEFAULT_PRIORITY
    return priority


def add_task(tasks, title, priority=DEFAULT_PRIORITY):
    """Add a new task and return it. Priority is high, medium (default) or low."""
    title = title.strip()
    if not title:
        raise ValueError("Task title cannot be empty")
    priority = parse_priority(priority)
    next_id = max((t["id"] for t in tasks), default=0) + 1
    task = {"id": next_id, "title": title, "done": False, "priority": priority}
    tasks.append(task)
    return task


def complete_task(tasks, task_id):
    """Mark a task as done and return it."""
    for task in tasks:
        if task["id"] == task_id:
            task["done"] = True
            return task
    raise ValueError(f"No task with id {task_id}")


def set_priority(tasks, task_id, priority):
    """Change the priority of a task and return it."""
    priority = parse_priority(priority)
    for task in tasks:
        if task["id"] == task_id:
            task["priority"] = priority
            return task
    raise ValueError(f"No task with id {task_id}")


def delete_task(tasks, task_id):
    """Remove a task and return it."""
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            return task
    raise ValueError(f"No task with id {task_id}")


def priority_sort_key(task):
    """Sort key for a task: its priority rank first, then its id."""
    return (PRIORITY_ORDER[get_priority(task)], task["id"])


def sort_by_priority(tasks):
    """Return a new list: high first, then medium, then low. Same priority keeps id order."""
    return sorted(tasks, key=priority_sort_key)


def filter_by_priority(tasks, priority):
    """Return a new list with only the tasks of one priority (old tasks count as medium)."""
    priority = parse_priority(priority)
    return [task for task in tasks if get_priority(task) == priority]


def format_tasks(tasks):
    """Turn the list of tasks into text for printing."""
    if not tasks:
        return "No tasks yet."
    lines = []
    for task in tasks:
        mark = "x" if task["done"] else " "
        lines.append(f"[{mark}] {task['id']}. {task['title']} ({get_priority(task)})")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Simple to-do app")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new task")
    p_add.add_argument("title", help="What you need to do")
    p_add.add_argument(
        "--priority",
        "-p",
        default=DEFAULT_PRIORITY,
        help="high, medium or low (default: medium)",
    )

    p_list = sub.add_parser("list", help="Show tasks (all, or only one priority)")
    p_list.add_argument(
        "--priority",
        "-p",
        help="show only tasks with this priority: high, medium or low",
    )

    p_done = sub.add_parser("done", help="Mark a task as done")
    p_done.add_argument("id", type=int, help="Task number")
    p_delete = sub.add_parser("delete", help="Delete a task")
    p_delete.add_argument("id", type=int, help="Task number")

    p_priority = sub.add_parser("priority", help="Change the priority of a task")
    p_priority.add_argument("id", type=int, help="Task number")
    p_priority.add_argument("level", help="high, medium or low")

    args = parser.parse_args(argv)
    tasks = load_tasks()

    try:
        if args.command == "add":
            task = add_task(tasks, args.title, args.priority)
            save_tasks(tasks)
            print(f"Added task {task['id']}: {task['title']} ({task['priority']})")
        elif args.command == "list":
            if args.priority is None:
                print(format_tasks(sort_by_priority(tasks)))
            else:
                level = parse_priority(args.priority)
                shown = filter_by_priority(tasks, level)
                if shown:
                    print(format_tasks(sort_by_priority(shown)))
                else:
                    print(f"No tasks with priority {level}.")
        elif args.command == "done":
            task = complete_task(tasks, args.id)
            save_tasks(tasks)
            print(f"Completed task {task['id']}: {task['title']}")
        elif args.command == "delete":
            task = delete_task(tasks, args.id)
            save_tasks(tasks)
            print(f"Deleted task {task['id']}: {task['title']}")
            print(f"{len(tasks)} task(s) left")
        elif args.command == "priority":
            task = set_priority(tasks, args.id, args.level)
            save_tasks(tasks)
            print(f"Set priority of task {task['id']} to {task['priority']}: {task['title']}")
    except ValueError as error:
        print(f"Error: {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
