# Demo Guide: Making a Change the SDLC Way vs the SDD Way

**Goal of the demo:** show the same kind of change made in two ways, and what is different.

| | Part 1: Normal SDLC | Part 2: SDD |
|---|---|---|
| Feature added | Delete a task | Task priority (high / medium / low) |
| Who writes the code | **You**, by hand | **Claude Code**, from your spec |
| Git steps | checkout → commit → PR → approve → merge | **same** |

**People:**
- **You:** the developer
- **Your friend:** the reviewer who approves the Pull Request (PR)

---

## Step 0: One-time setup (do this before the demo)

### 0.1 Install the tools (on your computer)

| Tool | How to check it's installed |
|---|---|
| Python 3.11 or newer | `python --version` |
| Git | `git --version` |
| Claude Code | `claude --version` |
| uv (needed for Spec Kit) | `uv --version`. If missing: `pip install uv` |

### 0.2 Install Spec Kit (the SDD tool)

```bash
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git
specify version
```

### 0.3 Put this project on GitHub

1. On GitHub, click **New repository**. Name it `todo-sdd-demo`, make it **Public**, and **don't** tick "Add a README".
2. In a terminal, inside this project folder:

```bash
git init
git add .
git commit -m "Initial to-do app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/todo-sdd-demo.git
git push -u origin main
```

### 0.4 Add your friend as a reviewer

1. On your repo page: **Settings → Collaborators → Add people** → type your friend's GitHub username.
2. Your friend gets an email and must click **Accept invitation**.

### 0.5 (Optional but good) Make approval required

**Settings → Branches → Add branch protection rule** (newer GitHub shows **Rules → Rulesets**)
- Branch name: `main`
- Tick **Require a pull request before merging**
- Tick **Require approvals**, set to **1**
- Save

Now nobody can put code into `main` without your friend's approval. This is how real teams work.

### 0.6 Check the app works

```bash
pip install -r requirements.txt
pytest
python todo.py add "Buy milk"
python todo.py list
```

You should see `7 passed` and your task in the list.

---

## Part 1: The normal SDLC way (you write the code)

**Feature:** let users delete a task: `python todo.py delete 1`

### Step 1: Checkout a new branch

```bash
git checkout main
git pull
git checkout -b feature/delete-task
```

> Say in the demo: *"I'm making my own copy (branch) so I don't break the main code."*

### Step 2: Requirements and design (in your head / on paper)

In normal SDLC the requirement is usually just a short sentence from the boss or the teacher:
> "Users should be able to delete a task by its number."

You decide the design yourself: a new `delete_task()` function plus a new `delete` command.

### Step 3: Write the code by hand

Open `todo.py`.

**(a)** Add this function **above** `def format_tasks(tasks):`

```python
def delete_task(tasks, task_id):
    """Remove a task and return it."""
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            return task
    raise ValueError(f"No task with id {task_id}")
```

**(b)** In `main()`, add these lines **just above** `args = parser.parse_args(argv)`

```python
    p_delete = sub.add_parser("delete", help="Delete a task")
    p_delete.add_argument("id", type=int, help="Task number")
```

**(c)** In `main()`, add this **after** the `elif args.command == "done":` block (same indentation as the other `elif`s)

```python
        elif args.command == "delete":
            task = delete_task(tasks, args.id)
            save_tasks(tasks)
            print(f"Deleted task {task['id']}: {task['title']}")
```

### Step 4: Write tests by hand

Add to the end of `test_todo.py`:

```python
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
```

### Step 5: Test it

```bash
pytest
python todo.py add "Buy milk"
python todo.py delete 1
python todo.py list
```

You should see `9 passed`.

### Step 6: Commit and push

```bash
git add todo.py test_todo.py
git commit -m "Add delete command"
git push -u origin feature/delete-task
```

### Step 7: Open the Pull Request

1. Go to your repo on GitHub. A yellow bar says **"feature/delete-task had recent pushes" → Compare & pull request**. Click it.
2. Title: `Add delete command`
3. Description: `Users can now delete a task with: python todo.py delete <id>`
4. On the right, under **Reviewers**, select your friend.
5. Click **Create pull request**.

### Step 8: Your friend reviews

Your friend opens the PR and:
1. Clicks the **Files changed** tab → reads the **code** (this is all there is to check).
2. For the demo, your friend asks for one change. Click **Review changes → Request changes** and write:
   > "Please also show how many tasks are left after deleting."
3. Clicks **Submit review**.

### Step 9: You fix it by hand

In `todo.py`, under the `print(f"Deleted task ...")` line, add (same indentation):

```python
            print(f"{len(tasks)} task(s) left")
```

```bash
pytest
git add todo.py
git commit -m "Show tasks left after delete"
git push
```

The PR updates automatically.

### Step 10: Approve and merge

Your friend: **Files changed → Review changes → Approve → Submit review**.
Then click **Merge pull request → Confirm merge**.

Finally, on your computer:

```bash
git checkout main
git pull
```

> **Note for the comparison:** write down roughly how long Part 1 took, and that **you** wrote every line of code and tests.

---

## Part 2: The SDD way (you write the spec, AI writes the code)

**Feature:** task priority. Each task has a priority (high / medium / low), and the list shows high-priority tasks first.

### Step 1: Add Spec Kit to the project (one time)

Inside the project folder, on the `main` branch:

```bash
specify init --here --integration claude
```

> If that gives an error about `--integration`, your version is older. Use `specify init --here --ai claude` instead.
> If it asks whether to continue in a non-empty folder, answer **yes**.

This creates two folders:
- `.specify/`: templates and scripts (what a spec / plan / tasks file should look like)
- `.claude/`: the slash commands that Claude Code will use

Commit this setup straight away so it's not mixed into the feature PR:

```bash
git add .
git commit -m "Add Spec Kit setup"
git push
```

> If you turned on branch protection in step 0.5, GitHub won't let you push to `main` directly. Then put this on a branch (`git checkout -b setup/spec-kit`), push, and open a quick PR for your friend to approve first.

### Step 2: Start Claude Code

```bash
claude
```

Now you type the commands **inside Claude Code**.

> Depending on your Spec Kit version, the commands are written `/speckit.specify` or `/speckit-specify`. Type `/speckit` and choose from the list that appears.

### Step 3: Constitution (the project's rules, one time)

```
/speckit.constitution This is a small Python command-line to-do app. Rules: use only the Python standard library (pytest for tests). Keep code simple and readable for students. Every new feature must have pytest tests. Old tasks.json files must keep working after any change.
```

Claude writes `.specify/memory/constitution.md`. **Open it and read it.**

### Step 4: Specify, which also does the checkout

```
/speckit.specify Users should be able to give each task a priority: high, medium or low. When adding a task, priority is optional and defaults to medium. The list command should show the priority next to each task, and show high-priority tasks first, then medium, then low. Users should be able to change the priority of an existing task. Tasks saved before this feature (with no priority) must still work and count as medium.
```

What happens:
- Spec Kit **creates a new branch for you**, named something like `001-task-priority`. This is the **checkout step, done automatically**.
- Claude writes `specs/001-task-priority/spec.md`.

Check the branch:

```bash
git branch
```

> If no new branch was created, make one yourself: `git checkout -b 001-task-priority`

**Open `spec.md` and read it.** This is the most important file in SDD. If something is wrong, fix it now.

### Step 5: (Optional) Clarify

```
/speckit.clarify
```

Claude asks questions about anything unclear in the spec. Answer them; the spec gets updated.

### Step 6: Plan

```
/speckit.plan Keep using argparse and the existing tasks.json file. Store priority as a string field on each task.
```

Claude writes `plan.md` (the technical design) in the same `specs/...` folder. **Read it.**

### Step 7: Tasks

```
/speckit.tasks
```

Claude writes `tasks.md`, a numbered checklist of small steps. **Read it.**

### Step 8: Implement (the AI writes the code)

```
/speckit.implement
```

Claude follows `tasks.md`, changes `todo.py` and `test_todo.py`, and ticks off each task.

### Step 9: Test it yourself

Exit Claude Code (type `/exit`), then:

```bash
pytest
python todo.py add "Submit assignment" --priority high
python todo.py add "Buy milk"
python todo.py list
```

> The exact command words may differ slightly from the above because the AI chose them. Check `python todo.py --help`. This is a good point to show in the demo: **the spec decides *what*, the AI decides *how*.**

### Step 10: Commit and push

```bash
git add .
git commit -m "Add task priority (spec, plan, tasks and code)"
git push -u origin 001-task-priority
```

(Use your real branch name from `git branch`.)

### Step 11: Open the Pull Request

Same as Part 1:
- Title: `Add task priority`
- Description: `Spec: specs/001-task-priority/spec.md. Code written by Claude Code from the spec.`
- Reviewer: your friend → **Create pull request**

### Step 12: Your friend reviews, in a different order

Your friend opens **Files changed** and checks in this order:
1. **`spec.md` first:** *"Is this what we actually want?"*
2. **`plan.md` and `tasks.md`:** *"Is the approach sensible?"*
3. **The code last:** *"Does the code do what the spec says?"*

For the demo, your friend asks for a change: **Review changes → Request changes**
> "Please also let me show only one priority, e.g. `list --priority high`."

### Step 13: You fix it by changing the **spec**, not the code ⭐

This is the key moment of the demo.

1. Open `specs/001-task-priority/spec.md` and add this line to the requirements:
   > Users can filter the list to show only tasks of one priority (for example only high).
2. Start Claude Code again (`claude`) and run:

```
The spec in specs/001-task-priority/spec.md has a new requirement (filter the list by priority). Update plan.md and tasks.md to match.
```

```
/speckit.implement
```

3. Test and push:

```bash
pytest
git add .
git commit -m "Spec change: filter list by priority"
git push
```

> Say in the demo: *"In Part 1 I changed the code myself. In SDD I changed the spec, and the AI updated the plan, tasks and code."*

### Step 14: Approve and merge

Your friend: **Review changes → Approve → Submit review → Merge pull request**.

```bash
git checkout main
git pull
```

---

## Part 3: Show the comparison (end of demo)

Fill this table in with what actually happened in your demo:

| | Part 1: SDLC | Part 2: SDD |
|---|---|---|
| Checkout (branch) | Made by hand: `git checkout -b` | Made automatically by `/speckit.specify` |
| Requirement written down? | One sentence, not saved anywhere | Full `spec.md`, saved in the repo |
| Design | In the developer's head | `plan.md`, saved in the repo |
| Who wrote the code and tests | Me | Claude Code |
| Files in the PR | Code + tests | Spec + plan + tasks + code + tests |
| What the reviewer checked | Code only | Spec first, then plan, then code |
| How the change request was handled | I edited the code | I edited the spec; the AI updated the code |
| Time taken | ___ minutes | ___ minutes |
| Lines of code I typed | ___ | ___ |

### Key message for your sir

1. **The Git process is the same:** checkout → PR → review → approve → merge.
2. **What changes is the middle part:** in SDD, humans write the **spec** and the AI writes the **code**.
3. **The PR and the review change:** the reviewer checks the **spec first**, because if the spec is wrong, the code will be wrong too.
4. **A human still approves.** The AI doesn't approve its own work.

---

## If something goes wrong

| Problem | Fix |
|---|---|
| `specify: command not found` | Close and reopen the terminal. Or run `uv tool update-shell` and reopen. |
| `/speckit...` commands don't show in Claude Code | Make sure you started `claude` **inside** the project folder, after `specify init`. |
| Friend can't click Approve | They haven't accepted the collaborator invitation yet (step 0.4). |
| You can't approve your own PR | Correct, GitHub doesn't allow it. Your friend must approve. |
| `git push` asks for a password | GitHub needs a Personal Access Token, or sign in with GitHub Desktop / `gh auth login`. |
| Tests fail after `/speckit.implement` | Tell Claude: `pytest is failing, please fix it`. This is normal; that's why we review. |
