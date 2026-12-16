# Feature Specification: Task Priority

**Feature Branch**: `001-task-priority`

**Created**: 2026-12-16

**Status**: Draft

**Input**: User description: "Users should be able to give each task a priority: high, medium or low. When adding a task, priority is optional and defaults to medium. The list command should show the priority next to each task, and show high-priority tasks first, then medium, then low. Users should be able to change the priority of an existing task. Tasks saved before this feature (with no priority) must still work and count as medium."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Add a task with a priority (Priority: P1)

When adding a new task, the user can say how important it is: high, medium or low. If they do
not say, the task is medium priority.

**Why this priority**: Without a way to set priority there is nothing to show or sort. This is
the smallest slice that adds value on its own.

**Independent Test**: Add one task with a priority and one without, then check the saved tasks:
the first has the chosen priority, the second is medium.

**Acceptance Scenarios**:

1. **Given** an empty task list, **When** the user adds "Pay rent" with priority high, **Then**
   the task is saved with priority high and the confirmation message names the task.
2. **Given** an empty task list, **When** the user adds "Buy milk" without a priority, **Then**
   the task is saved with priority medium.
3. **Given** any task list, **When** the user adds a task with a priority that is not high,
   medium or low (for example "urgent"), **Then** the user sees an error that lists the allowed
   values, and no task is added.

---

### User Story 2 - See tasks ordered by priority (Priority: P2)

When listing tasks, the user sees each task's priority next to it, with high-priority tasks at
the top, then medium, then low.

**Why this priority**: This is where the user actually benefits from priorities: the most
important work is shown first.

**Independent Test**: Create tasks with mixed priorities in a random order, list them, and check
the order and the priority shown on each line.

**Acceptance Scenarios**:

1. **Given** tasks "A" (low), "B" (high) and "C" (medium) added in that order, **When** the user
   lists tasks, **Then** they appear in the order B, C, A, and each line shows its priority.
2. **Given** two tasks with the same priority, **When** the user lists tasks, **Then** they keep
   the order in which they were added (lower task number first).
3. **Given** a completed high-priority task and an open low-priority task, **When** the user
   lists tasks, **Then** the completed task is still shown first, marked as done.
4. **Given** no tasks, **When** the user lists tasks, **Then** they see the same "no tasks"
   message as before this feature.

---

### User Story 3 - Change a task's priority (Priority: P3)

The user can change the priority of a task that already exists, using its task number.

**Why this priority**: Priorities change over time, but users can work around this by deleting
and re-adding a task, so it is less critical than setting and seeing priorities.

**Independent Test**: Add a task, change its priority, list tasks, and check the new priority is
shown and the task has moved to the right place.

**Acceptance Scenarios**:

1. **Given** task 1 with priority medium, **When** the user sets its priority to high, **Then**
   task 1 is saved with priority high and the user sees a confirmation with the task number,
   title and new priority.
2. **Given** no task number 99, **When** the user tries to change the priority of task 99,
   **Then** the user sees an error saying there is no task with that number, and nothing is
   changed.
3. **Given** task 1 exists, **When** the user tries to set its priority to a value that is not
   high, medium or low, **Then** the user sees an error that lists the allowed values, and the
   task's priority is unchanged.

---

### User Story 4 - Old task lists keep working (Priority: P1)

A user who saved tasks before this feature existed can keep using the app with their existing
task list. Their old tasks are treated as medium priority.

**Why this priority**: The project constitution requires that old task files keep working.
Losing or breaking a user's existing tasks is not acceptable.

**Independent Test**: Start from a saved task list written before this feature (tasks with only
a number, title and done flag), then list, add, complete, delete and change priority. Every
command works and old tasks show as medium.

**Acceptance Scenarios**:

1. **Given** a saved task list from before this feature, **When** the user lists tasks, **Then**
   every old task is shown with priority medium and no error occurs.
2. **Given** a saved task list from before this feature, **When** the user adds a high-priority
   task and lists tasks, **Then** the new task is shown above the old (medium) tasks.
3. **Given** a saved task list from before this feature, **When** the user marks an old task as
   done or deletes it, **Then** the command works exactly as it did before this feature.
4. **Given** a saved task list from before this feature, **When** the user changes an old task's
   priority to low, **Then** that task is saved as low and shown below the medium tasks.

---

### Edge Cases

- Priority typed in a different case (for example "High" or "LOW"): accepted and treated the
  same as the lowercase value.
- Priority value that is not high, medium or low, when adding or changing: rejected with an error
  that lists the allowed values; nothing is saved.
- Setting a task's priority to the value it already has: succeeds and shows the normal
  confirmation.
- A saved task whose priority value is missing: treated as medium.
- A saved task whose priority value is not one of the allowed values (for example after the file
  was edited by hand): treated as medium when listing and sorting, without crashing.
- Changing the priority of a completed task: allowed; the task stays completed.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Every task MUST have a priority of exactly one of: high, medium or low.
- **FR-002**: Users MUST be able to give a priority when adding a task. Giving one MUST be
  optional.
- **FR-003**: A task added without a priority MUST get priority medium.
- **FR-004**: The system MUST reject any priority value other than high, medium or low (ignoring
  upper/lower case), show an error that lists the allowed values, and not change any saved data.
- **FR-005**: The task list MUST show each task's priority on the same line as the task.
- **FR-006**: The task list MUST show all high-priority tasks first, then medium, then low.
- **FR-007**: Within the same priority, tasks MUST be listed in the order they were added (by
  task number, lowest first).
- **FR-008**: Completed tasks MUST be sorted by priority in the same way as open tasks, and still
  show as done.
- **FR-009**: Users MUST be able to change the priority of an existing task by giving its task
  number and the new priority.
- **FR-010**: Changing the priority of a task number that does not exist MUST show an error and
  MUST NOT change any saved data.
- **FR-011**: After a successful priority change, the user MUST see a confirmation that includes
  the task number, title and new priority.
- **FR-012**: Tasks saved before this feature (with no priority) MUST load without error and
  MUST be treated as medium for display and ordering.
- **FR-013**: All existing commands (add, list, done, delete) MUST keep working on task lists
  saved before this feature, with the same behaviour apart from the priority shown in the list.
- **FR-014**: Changing a task's priority MUST NOT change its number, title or done status.
- **FR-015**: The new priority option and command MUST appear in the app's built-in help and in
  the README.
- **FR-016**: Users MUST be able to show only the tasks of one priority, for example `list --priority high`. Without this option, `list` shows all tasks as before. An invalid priority value MUST print an error and exit with code 1.

### Key Entities

- **Task**: One item on the to-do list. Has a task number, a title, a done flag and (new) a
  priority. The priority is one of high, medium or low; when it is missing it is read as medium.
- **Priority**: An ordered level of importance with three values. Order for listing: high first,
  then medium, then low. Default: medium.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user can add a task with a priority in a single command, with no more steps than
  adding a task today.
- **SC-002**: In 100% of task listings, every high-priority task appears above every medium task,
  and every medium task appears above every low task.
- **SC-003**: A user can change a task's priority in a single command.
- **SC-004**: 100% of task lists saved before this feature load and work with every command, with
  no manual editing and no data lost.
- **SC-005**: Every invalid priority or unknown task number gives a clear error message, and in
  100% of these cases the saved task list is left unchanged.

## Assumptions

- Priority input is not case-sensitive; it is stored and shown in lowercase.
- The priority is shown as a word (for example "high"), not as a symbol or colour, so it reads
  well in any terminal.
- Tasks with equal priority keep their existing relative order (task number order); no other
  sorting (by date, done status or title) is added.
- Completed tasks are not hidden or moved to the bottom; only priority affects order.
- An old task gets an explicit priority saved only when the user changes it; until then it stays
  without one in the file and is read as medium. Either way the file stays readable by this
  version of the app.
- The app's current single-user, single-file, command-line setup is unchanged.
