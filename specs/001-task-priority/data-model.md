# Data Model: Task Priority

**Feature**: [spec.md](./spec.md) | **Research**: [research.md](./research.md)

## Entity: Task

One object in the JSON list stored in `tasks.json`.

| Field      | Type    | Required | Notes                                                         |
|------------|---------|----------|---------------------------------------------------------------|
| `id`       | integer | yes      | Unchanged. Next id = highest existing id + 1.                 |
| `title`    | string  | yes      | Unchanged. Non-empty after trimming spaces.                   |
| `done`     | boolean | yes      | Unchanged.                                                    |
| `priority` | string  | **no**   | **New.** `"high"`, `"medium"` or `"low"`. Missing = medium.   |

### Validation rules

- `priority` input is accepted in any letter case and stored in lowercase (FR-004).
- Any other value given by the user is rejected with
  `Priority must be one of: high, medium, low`; nothing is saved (FR-004, SC-005).
- On read, a missing `priority`, or a stored value that is not one of the three, is treated as
  `"medium"` (FR-012, spec edge cases). The stored value itself is not rewritten.
- Changing `priority` never changes `id`, `title` or `done` (FR-014).

### Examples

Task saved before this feature (still valid, read as medium):

```json
{"id": 2, "title": "Call Ali", "done": false}
```

Task saved by this feature:

```json
{"id": 3, "title": "Pay rent", "done": false, "priority": "high"}
```

## Value set: Priority

| Value    | Sort rank | Default |
|----------|-----------|---------|
| `high`   | 0         |         |
| `medium` | 1         | yes     |
| `low`    | 2         |         |

Listing order: sort rank ascending, then `id` ascending (FR-006, FR-007, FR-008).

## State transitions

`priority` can move between any two values at any time, on open or completed tasks:

```text
          priority <id> <level>
 high  <──────────────────────>  medium  <──────────────────────>  low
   ^                                                                 ^
   └─────────────────────────────────────────────────────────────────┘
 (missing in old file) ──read as──> medium ──priority <id> <level>──> stored value
```

`done` behaves as before (`false → true` via `done <id>`) and is independent of `priority`.

## Constants (in `todo.py`)

- `PRIORITIES = ("high", "medium", "low")`
- `DEFAULT_PRIORITY = "medium"`
- `PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}`
