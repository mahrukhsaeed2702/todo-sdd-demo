"""Tests for todo.py. Run with:  pytest"""
import json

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
    assert todo.format_tasks(tasks) == "[ ] 1. Buy milk (medium)\n[x] 2. Call Ali (medium)"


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

# --- Priority helpers ---------------------------------------------------


@pytest.mark.parametrize(
    "value, expected",
    [
        ("high", "high"),
        ("medium", "medium"),
        ("low", "low"),
        ("High", "high"),
        (" LOW ", "low"),
    ],
)
def test_parse_priority_accepts_levels(value, expected):
    assert todo.parse_priority(value) == expected


@pytest.mark.parametrize("value", ["urgent", ""])
def test_parse_priority_rejects_other_values(value):
    with pytest.raises(ValueError, match="Priority must be one of: high, medium, low"):
        todo.parse_priority(value)


def test_get_priority_returns_stored_value():
    task = {"id": 1, "title": "Buy milk", "done": False, "priority": "low"}
    assert todo.get_priority(task) == "low"


def test_get_priority_missing_means_medium():
    old_task = {"id": 1, "title": "Buy milk", "done": False}
    assert todo.get_priority(old_task) == "medium"


def test_get_priority_unknown_value_means_medium():
    task = {"id": 1, "title": "Buy milk", "done": False, "priority": "urgent"}
    assert todo.get_priority(task) == "medium"


# --- User Story 1: add a task with a priority ---------------------------


def test_add_task_default_priority_is_medium():
    tasks = []
    task = todo.add_task(tasks, "Buy milk")
    assert task["priority"] == "medium"


def test_add_task_with_priority():
    tasks = []
    task = todo.add_task(tasks, "Pay rent", "high")
    assert task["priority"] == "high"


def test_add_task_priority_is_stored_lowercase():
    tasks = []
    task = todo.add_task(tasks, "Walk dog", "LOW")
    assert task["priority"] == "low"


def test_add_task_rejects_bad_priority():
    tasks = []
    with pytest.raises(ValueError):
        todo.add_task(tasks, "Pay rent", "urgent")
    assert tasks == []


def read_file(path):
    """Helper for tests: read tasks.json from a folder as a Python list."""
    return json.loads((path / "tasks.json").read_text(encoding="utf-8"))


def test_cli_add_with_priority(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert todo.main(["add", "Pay rent", "--priority", "high"]) == 0
    assert capsys.readouterr().out == "Added task 1: Pay rent (high)\n"
    assert read_file(tmp_path)[0]["priority"] == "high"


def test_cli_add_without_priority(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert todo.main(["add", "Buy milk"]) == 0
    assert capsys.readouterr().out == "Added task 1: Buy milk (medium)\n"
    assert read_file(tmp_path)[0]["priority"] == "medium"


def test_cli_add_short_option_any_case(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert todo.main(["add", "Walk dog", "-p", "LOW"]) == 0
    assert capsys.readouterr().out == "Added task 1: Walk dog (low)\n"


def test_cli_add_bad_priority(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert todo.main(["add", "X", "--priority", "urgent"]) == 1
    assert capsys.readouterr().out == "Error: Priority must be one of: high, medium, low\n"
    assert not (tmp_path / "tasks.json").exists()


def test_cli_add_to_old_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    old_task = {"id": 1, "title": "Old", "done": False}
    (tmp_path / "tasks.json").write_text(json.dumps([old_task]), encoding="utf-8")
    assert todo.main(["add", "New", "--priority", "high"]) == 0
    saved = read_file(tmp_path)
    assert saved[0] == old_task
    assert saved[1]["id"] == 2
    assert saved[1]["priority"] == "high"


# --- User Story 2: list ordered by priority -----------------------------


def titles(tasks):
    """Helper for tests: the titles of a list of tasks, in order."""
    return [t["title"] for t in tasks]


def test_sort_by_priority_high_medium_low():
    tasks = []
    todo.add_task(tasks, "A", "low")
    todo.add_task(tasks, "B", "high")
    todo.add_task(tasks, "C", "medium")
    assert titles(todo.sort_by_priority(tasks)) == ["B", "C", "A"]


def test_sort_by_priority_same_level_keeps_id_order():
    tasks = []
    todo.add_task(tasks, "First", "high")
    todo.add_task(tasks, "Second", "high")
    todo.add_task(tasks, "Third", "high")
    assert titles(todo.sort_by_priority(tasks)) == ["First", "Second", "Third"]


def test_sort_by_priority_done_tasks_sorted_too():
    tasks = []
    todo.add_task(tasks, "Open low", "low")
    todo.add_task(tasks, "Done high", "high")
    todo.complete_task(tasks, 2)
    assert titles(todo.sort_by_priority(tasks)) == ["Done high", "Open low"]


def test_sort_by_priority_old_task_counts_as_medium():
    tasks = [
        {"id": 1, "title": "Low", "done": False, "priority": "low"},
        {"id": 2, "title": "Old", "done": False},
        {"id": 3, "title": "High", "done": False, "priority": "high"},
    ]
    assert titles(todo.sort_by_priority(tasks)) == ["High", "Old", "Low"]


def test_sort_by_priority_does_not_change_input():
    tasks = []
    todo.add_task(tasks, "A", "low")
    todo.add_task(tasks, "B", "high")
    todo.sort_by_priority(tasks)
    assert titles(tasks) == ["A", "B"]


def test_format_tasks_shows_each_priority():
    tasks = [
        {"id": 1, "title": "Pay rent", "done": False, "priority": "high"},
        {"id": 2, "title": "Walk dog", "done": True, "priority": "low"},
        {"id": 3, "title": "Old task", "done": False},
    ]
    assert todo.format_tasks(tasks) == (
        "[ ] 1. Pay rent (high)\n"
        "[x] 2. Walk dog (low)\n"
        "[ ] 3. Old task (medium)"
    )


def test_cli_list_sorted_by_priority(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    todo.main(["add", "A", "--priority", "low"])
    todo.main(["add", "B", "--priority", "high"])
    todo.main(["add", "C", "--priority", "medium"])
    todo.main(["add", "D", "--priority", "high"])
    todo.main(["done", "4"])
    capsys.readouterr()  # ignore the output of the setup commands
    assert todo.main(["list"]) == 0
    assert capsys.readouterr().out == (
        "[ ] 2. B (high)\n"
        "[x] 4. D (high)\n"
        "[ ] 3. C (medium)\n"
        "[ ] 1. A (low)\n"
    )


# --- User Story 3: change a task's priority -----------------------------


def test_set_priority_changes_only_priority():
    tasks = []
    todo.add_task(tasks, "Pay rent")
    task = todo.set_priority(tasks, 1, "high")
    assert task == {"id": 1, "title": "Pay rent", "done": False, "priority": "high"}
    assert tasks[0] is task


def test_set_priority_on_done_task():
    tasks = []
    todo.add_task(tasks, "Pay rent")
    todo.complete_task(tasks, 1)
    todo.set_priority(tasks, 1, "low")
    assert tasks[0]["done"] is True
    assert tasks[0]["priority"] == "low"


def test_set_priority_same_value():
    tasks = []
    todo.add_task(tasks, "Pay rent", "high")
    assert todo.set_priority(tasks, 1, "high")["priority"] == "high"


def test_set_priority_any_case():
    tasks = []
    todo.add_task(tasks, "Pay rent")
    assert todo.set_priority(tasks, 1, "High")["priority"] == "high"


def test_set_priority_unknown_id():
    with pytest.raises(ValueError, match="No task with id 99"):
        todo.set_priority([], 99, "high")


def test_set_priority_bad_value_leaves_task_unchanged():
    tasks = []
    todo.add_task(tasks, "Pay rent", "low")
    with pytest.raises(ValueError):
        todo.set_priority(tasks, 1, "urgent")
    assert tasks[0]["priority"] == "low"


def test_cli_priority_command(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    todo.main(["add", "Pay rent", "--priority", "high"])
    capsys.readouterr()
    assert todo.main(["priority", "1", "low"]) == 0
    assert capsys.readouterr().out == "Set priority of task 1 to low: Pay rent\n"
    assert read_file(tmp_path)[0]["priority"] == "low"


@pytest.mark.parametrize(
    "args, error",
    [
        (["priority", "99", "high"], "Error: No task with id 99\n"),
        (["priority", "1", "urgent"], "Error: Priority must be one of: high, medium, low\n"),
    ],
)
def test_cli_priority_errors_leave_file_unchanged(tmp_path, monkeypatch, capsys, args, error):
    monkeypatch.chdir(tmp_path)
    todo.main(["add", "Pay rent", "--priority", "high"])
    before = (tmp_path / "tasks.json").read_text(encoding="utf-8")
    capsys.readouterr()
    assert todo.main(args) == 1
    assert capsys.readouterr().out == error
    assert (tmp_path / "tasks.json").read_text(encoding="utf-8") == before


# --- User Story 4: task lists saved before this feature -----------------

OLD_TASKS = [
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Call Ali", "done": True},
]


@pytest.fixture
def old_tasks_file(tmp_path, monkeypatch):
    """A tasks.json written before priorities existed, in a temp folder."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "tasks.json").write_text(json.dumps(OLD_TASKS), encoding="utf-8")
    return tmp_path


def test_old_file_list_shows_medium(old_tasks_file, capsys):
    assert todo.main(["list"]) == 0
    assert capsys.readouterr().out == "[ ] 1. Buy milk (medium)\n[x] 2. Call Ali (medium)\n"


def test_old_file_new_high_task_listed_first(old_tasks_file, capsys):
    todo.main(["add", "Urgent", "--priority", "high"])
    capsys.readouterr()
    todo.main(["list"])
    assert capsys.readouterr().out.splitlines()[0] == "[ ] 3. Urgent (high)"


def test_old_file_done_and_delete_still_work(old_tasks_file, capsys):
    assert todo.main(["done", "1"]) == 0
    assert capsys.readouterr().out == "Completed task 1: Buy milk\n"
    assert todo.main(["delete", "2"]) == 0
    assert capsys.readouterr().out == "Deleted task 2: Call Ali\n1 task(s) left\n"
    assert read_file(old_tasks_file) == [{"id": 1, "title": "Buy milk", "done": True}]


def test_old_file_change_priority(old_tasks_file, capsys):
    assert todo.main(["priority", "1", "low"]) == 0
    assert read_file(old_tasks_file)[0]["priority"] == "low"
    capsys.readouterr()
    todo.main(["list"])
    assert capsys.readouterr().out == "[x] 2. Call Ali (medium)\n[ ] 1. Buy milk (low)\n"


def test_old_file_load_and_save_adds_no_priority(old_tasks_file):
    path = old_tasks_file / "tasks.json"
    todo.save_tasks(todo.load_tasks(path), path)
    assert read_file(old_tasks_file) == OLD_TASKS


# --- FR-016: filter the list by priority --------------------------------


def mixed_tasks():
    """Helper for tests: tasks of every priority, plus an old one and a bad one."""
    return [
        {"id": 1, "title": "A", "done": False, "priority": "low"},
        {"id": 2, "title": "B", "done": False, "priority": "high"},
        {"id": 3, "title": "Old", "done": False},
        {"id": 4, "title": "D", "done": True, "priority": "high"},
        {"id": 5, "title": "Bad", "done": False, "priority": "urgent"},
    ]


def test_filter_by_priority_keeps_only_that_level():
    assert titles(todo.filter_by_priority(mixed_tasks(), "high")) == ["B", "D"]
    assert titles(todo.filter_by_priority(mixed_tasks(), "low")) == ["A"]


@pytest.mark.parametrize("level", ["HIGH", " high "])
def test_filter_by_priority_any_case(level):
    assert titles(todo.filter_by_priority(mixed_tasks(), level)) == ["B", "D"]


def test_filter_by_priority_old_and_bad_values_count_as_medium():
    assert titles(todo.filter_by_priority(mixed_tasks(), "medium")) == ["Old", "Bad"]


def test_filter_by_priority_no_match():
    tasks = [{"id": 1, "title": "A", "done": False, "priority": "low"}]
    assert todo.filter_by_priority(tasks, "high") == []


def test_filter_by_priority_rejects_bad_level():
    with pytest.raises(ValueError, match="Priority must be one of: high, medium, low"):
        todo.filter_by_priority(mixed_tasks(), "urgent")


def test_filter_by_priority_does_not_change_input():
    tasks = mixed_tasks()
    todo.filter_by_priority(tasks, "high")
    assert tasks == mixed_tasks()


@pytest.fixture
def four_tasks_file(tmp_path, monkeypatch, capsys):
    """The four tasks from contracts/cli.md: low A, high B, medium C, high D (done)."""
    monkeypatch.chdir(tmp_path)
    todo.main(["add", "A", "--priority", "low"])
    todo.main(["add", "B", "--priority", "high"])
    todo.main(["add", "C", "--priority", "medium"])
    todo.main(["add", "D", "--priority", "high"])
    todo.main(["done", "4"])
    capsys.readouterr()  # ignore the output of the setup commands
    return tmp_path


def test_cli_list_filter_high(four_tasks_file, capsys):
    assert todo.main(["list", "--priority", "high"]) == 0
    assert capsys.readouterr().out == "[ ] 2. B (high)\n[x] 4. D (high)\n"


def test_cli_list_filter_short_option_any_case(four_tasks_file, capsys):
    assert todo.main(["list", "-p", "LOW"]) == 0
    assert capsys.readouterr().out == "[ ] 1. A (low)\n"


def test_cli_list_filter_no_match(four_tasks_file, capsys):
    todo.main(["delete", "1"])
    capsys.readouterr()
    assert todo.main(["list", "--priority", "low"]) == 0
    assert capsys.readouterr().out == "No tasks with priority low.\n"


def test_cli_list_filter_bad_level_leaves_file_unchanged(four_tasks_file, capsys):
    before = (four_tasks_file / "tasks.json").read_text(encoding="utf-8")
    assert todo.main(["list", "--priority", "urgent"]) == 1
    assert capsys.readouterr().out == "Error: Priority must be one of: high, medium, low\n"
    assert (four_tasks_file / "tasks.json").read_text(encoding="utf-8") == before


def test_cli_list_filter_no_tasks_file(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert todo.main(["list", "--priority", "high"]) == 0
    assert capsys.readouterr().out == "No tasks with priority high.\n"
    assert not (tmp_path / "tasks.json").exists()


def test_cli_list_filter_old_file_medium(old_tasks_file, capsys):
    assert todo.main(["list", "--priority", "medium"]) == 0
    assert capsys.readouterr().out == "[ ] 1. Buy milk (medium)\n[x] 2. Call Ali (medium)\n"


def test_cli_list_filter_old_file_high(old_tasks_file, capsys):
    assert todo.main(["list", "--priority", "high"]) == 0
    assert capsys.readouterr().out == "No tasks with priority high.\n"
