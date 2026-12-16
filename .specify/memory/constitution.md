<!--
Sync Impact Report
- Version change: (unratified template) → 1.0.0
- Modified principles (placeholders filled):
  - [PRINCIPLE_1_NAME] → I. Standard Library Only
  - [PRINCIPLE_2_NAME] → II. Simple, Readable Code for Students
  - [PRINCIPLE_3_NAME] → III. Every Feature Has pytest Tests
  - [PRINCIPLE_4_NAME] → IV. Backward-Compatible tasks.json
  - [PRINCIPLE_5_NAME] → removed (user gave four rules; no fifth principle defined)
- Added sections: Technical Constraints, Development Workflow, Governance
- Removed sections: none (Principle 5 slot dropped, see above)
- Templates: not modified by this command; plan/spec/tasks templates read this file at runtime
- Follow-up TODOs: none
-->

# To-Do App Constitution

## Core Principles

### I. Standard Library Only

- Application code MUST use only the Python standard library (for example `argparse`, `json`,
  `pathlib`).
- `pytest` is the only allowed third-party package, and it MUST be used for tests only.
- Adding any other dependency to `requirements.txt` or to an import is a constitution violation.

**Rationale**: Students can run the app with a plain Python install and nothing extra to learn
or install.

### II. Simple, Readable Code for Students

- Code MUST be easy for a beginner to read: small functions, clear names, and a short docstring
  on every function.
- Prefer plain lists, dicts and `if`/`for` over classes, decorators, metaprogramming or clever
  one-liners, unless the simple form is clearly harder to read.
- The app SHOULD stay in a single module (`todo.py`) with its tests in `test_todo.py`; splitting
  it up MUST be justified in the plan's Complexity Tracking table.
- Logic (pure functions such as `add_task`) MUST stay separate from input/output (`main`,
  `load_tasks`, `save_tasks`) so it can be tested without touching files.

**Rationale**: This project is a teaching demo; the code is read far more often than it is
changed.

### III. Every Feature Has pytest Tests

- Every new feature or behaviour change MUST come with `pytest` tests in the same change.
- Tests MUST cover the normal case and at least one error case (for example an unknown id or an
  empty title).
- Bug fixes MUST include a test that fails without the fix.
- The full test suite (`pytest`) MUST pass before a Pull Request is merged.

**Rationale**: Tests show students what "done" means and stop old features from breaking.

### IV. Backward-Compatible tasks.json

- Any `tasks.json` written by an earlier version of the app MUST still load and work after a
  change.
- Existing fields (`id`, `title`, `done`) MUST NOT be renamed, removed, or change type.
- New fields MUST be optional: code MUST supply a sensible default when a task does not have them
  (for example `task.get("due", None)`).
- Any change that touches the task format MUST include a test that loads an old-format task list
  and checks it still works.

**Rationale**: Users keep their existing task lists; an update must never lose or break their
data.

## Technical Constraints

- Language: Python 3, standard library only (see Principle I).
- Interface: command line via `argparse` (`python todo.py <command> ...`). Errors are printed as
  `Error: <message>` and the program returns exit code 1.
- Storage: a single JSON file, `tasks.json`, holding a list of task objects (see Principle IV).
- Testing: `pytest`, run from the repository root with `pytest`.

## Development Workflow

- Every change follows: create a branch → make the change → open a Pull Request → a reviewer
  approves → merge into `main`.
- Changes may be written by hand (normal SDLC) or from a spec with Spec Kit (SDD); both MUST meet
  this constitution.
- Reviewers MUST check each Pull Request against the four Core Principles before approving.
- The README MUST be updated when a new command is added.

## Governance

- This constitution overrides other project practices. If they conflict, this document wins.
- Amendments are made by a Pull Request that edits this file, explains the reason, and is
  approved by a reviewer.
- Versioning follows semantic versioning: MAJOR for removing or redefining a principle, MINOR for
  adding a principle or section or materially expanding guidance, PATCH for wording fixes.
- Every implementation plan MUST pass the Constitution Check; any exception MUST be recorded in
  the plan's Complexity Tracking table with a reason.

**Version**: 1.0.0 | **Ratified**: 2026-12-16 | **Last Amended**: 2026-12-16
