"""Tests for todo.py. Run with:  pytest"""
import pytest

import todo


def test_add_task_gives_increasing_ids():
    tasks = []
    first = todo.add_task(tasks, "Buy milk")
    second = todo.add_task(tasks, "Call Ali")
    assert first["id"] == 1
    assert second["id"] == 2
    assert len(tasks) == 2


def test_add_task_rejects_empty_title():
    with pytest.raises(ValueError):
        todo.add_task([], "   ")


def test_complete_task_marks_done():
    tasks = []
    todo.add_task(tasks, "Buy milk")
    todo.complete_task(tasks, 1)
    assert tasks[0]["done"] is True


def test_complete_task_unknown_id():
    with pytest.raises(ValueError):
        todo.complete_task([], 99)


def test_format_tasks():
    tasks = []
    todo.add_task(tasks, "Buy milk")
    todo.add_task(tasks, "Call Ali")
    todo.complete_task(tasks, 2)
    assert todo.format_tasks(tasks) == "[ ] 1. Buy milk\n[x] 2. Call Ali"


def test_format_empty():
    assert todo.format_tasks([]) == "No tasks yet."


def test_save_and_load(tmp_path):
    path = tmp_path / "tasks.json"
    tasks = []
    todo.add_task(tasks, "Buy milk")
    todo.save_tasks(tasks, path)
    assert todo.load_tasks(path) == tasks

def test_delete_task_removes_it():
    tasks = []
    todo.add_task(tasks, "Buy milk")
    todo.add_task(tasks, "Call Ali")
    deleted = todo.delete_task(tasks, 1)
    assert deleted["title"] == "Buy milk"
    assert [t["id"] for t in tasks] == [2]


def test_delete_task_unknown_id():
    with pytest.raises(ValueError):
        todo.delete_task([], 99)