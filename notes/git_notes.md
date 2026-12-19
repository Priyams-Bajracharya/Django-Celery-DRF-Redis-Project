# Git & GitHub – Complete Developer Notes

> A practical guide to understanding Git, managing code, collaborating with developers, and working with GitHub.

---

# 1. What is Git?

**Git is a Version Control System (VCS).**

It helps developers track changes made to their code over time.

Imagine you're working on a project. You:
- Write some code.
- Fix a bug.
- Add a new feature.
- Accidentally break something.
- Want to return to an earlier working version.

Without Git, managing these changes can become difficult.

Git solves this by allowing you to save snapshots of your project and track its history.

### Why do we use Git?

1. **Version Control:** Track every meaningful change.
2. **Backup:** Keep your code in a remote repository.
3. **Collaboration:** Multiple developers can work on the same project.
4. **Branching:** Work on different features independently.
5. **Recovery:** Return to previous versions when necessary.
6. **Code Review:** Allow teammates to review changes before merging them.

### What is GitHub?

Git and GitHub are NOT the same thing.

| Git | GitHub |
|---|---|
| Version control tool | Online platform |
| Runs locally on your computer | Hosts remote repositories |
| Tracks code changes | Allows collaboration |
| Manages branches and commits | Provides Pull Requests |
| Works without internet | Usually accessed through internet |

Other Git hosting platforms include GitLab and Bitbucket.

**Simple analogy:**

- Git = The tool that tracks your work.
- GitHub = The online place where you share and collaborate on that work.

---

# 2. How Git Works

Git has three important local areas and a remote repository.

### Git workflow diagram

```text
       Working Directory
       (Your actual files)
              |
              | git add
              v
       Staging Area
       (Changes selected
        for next commit)
              |
              | git commit
              v
       Local Repository
       (Saved snapshots)
              |
              | git push
              v
       Remote Repository
       (GitHub)
```

### 1. Working Directory

This is where you actually write and modify your code.

For example:

```python
def greet():
    print("Hello World")
```

When you modify a file, Git detects that it has changed.

### 2. Staging Area

The staging area is where you select which changes you want to include in your next commit.

Command:

```bash
git add filename.py
```

To stage all changes:

```bash
git add .
```

Think of staging as preparing changes before saving them.

### 3. Local Repository

When you commit, Git saves a snapshot of the staged changes.

```bash
git commit -m "Add greeting function"
```

A commit is a recorded point in your project's history.

### 4. Remote Repository

This is the repository hosted on GitHub.

To send your local commits to GitHub:

```bash
git push
```

---

# 3. Important Git Terminology

| Term | Meaning |
|---|---|
| Repository (Repo) | A project tracked by Git |
| Commit | A saved snapshot of changes |
| Branch | An independent line of development |
| Main | The primary branch of a project |
| Staging | Selecting changes for a commit |
| Merge | Combining changes from different branches |
| Clone | Downloading a repository to your computer |
| Pull | Fetching and integrating remote changes |
| Push | Sending local commits to a remote repository |
| Fetch | Downloading remote updates without integrating them |
| HEAD | Reference to your current commit |
| Remote | A reference to another repository |
| Origin | Conventional name for the default remote |
| Conflict | When Git cannot automatically combine changes |
| Pull Request (PR) | A request to merge changes into another branch |
| Fork | Your own GitHub copy of someone else's repository |
| Stash | Temporarily putting away uncommitted changes |
| .gitignore | Specifies files Git should ignore |

---

# 4. Installing and Configuring Git

Check whether Git is installed:

```bash
git --version
```

Set your Git identity:

```bash
git config --global user.name "Your Name"

git config --global user.email "your@email.com"
```

Check configuration:

```bash
git config --list
```

Check a specific setting:

```bash
git config user.name
```

### What does --global mean?

Git configuration has different levels:

- `--system`: Applies to all users on the machine.
- `--global`: Applies to your user account.
- `--local`: Applies only to the current repository.

Local configuration overrides global configuration.

For example:

```bash
git config --local user.name "Work Account"
```

This is useful if you want a different Git identity for a particular project.

---

# 5. Creating a Git Repository

Suppose you have a project called `my-project`.

```bash
mkdir my-project

cd my-project

git init
```

`git init` initializes Git inside the current directory.

Git creates a hidden directory called `.git`.

### Project structure

```text
my-project/
│
├── .git/
│   ├── objects/
│   ├── refs/
│   ├── HEAD
│   └── config
│
├── app.py
├── requirements.txt
└── README.md
```

The `.git` directory stores Git's internal information, including commits, branches, and configuration.

**Important:** Do not manually modify or delete `.git`.

Check repository status:

```bash
git status
```

---

# 6. Basic Git Workflow

This is one of the most important workflows to understand.

Imagine you create a file called `app.py`.

### Step 1: Check changes

```bash
git status
```

Git shows which files are modified, untracked, or staged.

### Step 2: Stage changes

```bash
git add app.py
```

Or stage everything:

```bash
git add .
```

### Step 3: Commit changes

```bash
git commit -m "Add initial application"
```

A good commit message describes what you changed.

Examples:

```bash
git commit -m "Add user authentication"

git commit -m "Fix API validation error"

git commit -m "Update database connection"
```

### Step 4: Check commit history

```bash
git log
```

A shorter version:

```bash
git log --oneline
```

### Complete workflow

```bash
git status

git add .

git commit -m "Describe your changes"

git status
```

Remember:

**Add → Commit → Push**

These three commands form the foundation of everyday Git usage.

---

# 7. Understanding Branches

A branch allows you to work on something independently without directly changing the main development line.

Imagine a team working on an application.

- Developer A works on login.
- Developer B works on dashboard.
- Developer C fixes bugs.

They should not all directly modify the main branch.

Instead, each developer creates a separate branch.

### Branch diagram

```text
                 main
                   |
                   |
                   A
                  / \
                 /   \
                B     C
               /       \
         feature-login  feature-dashboard
```

Conceptually, both branches started from the same point.

### Check existing branches

```bash
git branch
```

### Create a branch

```bash
git branch feature-login
```

### Switch branches

```bash
git switch feature-login
```

### Create and switch in one command

```bash
git switch -c feature-login
```

This is commonly used.

### Switch back to main

```bash
git switch main
```

### Delete a branch

```bash
git branch -d feature-login
```

Force-delete a branch:

```bash
git branch -D feature-login
```

Use `-D` carefully because it can delete an unmerged branch.

### Why are branches important?

Suppose you're working on a login feature.

You don't want incomplete login code to affect the main application.

You create:

```bash
git switch -c feature-login
```

You write the code, commit it, and eventually merge it into main.

This keeps the main branch stable while development happens separately.

---

# 8. Merging Branches

Merging combines changes from one branch into another.

Suppose your feature is complete and you want to merge it into main.

### Step 1: Switch to main

```bash
git switch main
```

### Step 2: Merge the feature branch

```bash
git merge feature-login
```

Git attempts to combine the changes.

### Merge diagram

```text
       main
        |
        A
        |
        B
         \
          C
          |
          D
       feature-login
```

After merging:

```text
       main
        |
        A
        |
        B
         \
          C
           \
            M
```

Here, `M` represents a merge commit in a typical three-way merge.

Note: Git can also perform a fast-forward merge without creating a separate merge commit.

---

# 9. Merge Conflicts

A merge conflict happens when Git cannot automatically decide how to combine changes.

Example:

Developer A changes:

```python
message = "Hello"
```

Developer B changes the same line:

```python
message = "Welcome"
```

When Git tries to merge both versions, it may produce:

```python
<<<<<<< HEAD
message = "Hello"
=======
message = "Welcome"
>>>>>>> feature-branch
```

These markers indicate the conflicting sections.

### How to resolve a conflict

1. Open the conflicting file.
2. Understand both changes.
3. Decide which version to keep, or combine them.
4. Remove the conflict markers.
5. Stage the resolved file.
6. Complete the merge.

For example:

```python
message = "Hello and Welcome"
```

Then:

```bash
git add app.py

git commit -m "Resolve merge conflict"
```

**Important:** Git does not automatically know which developer's code is correct. The developer must decide.

---

# 10. Working with GitHub (Remote Repositories)

So far, we've discussed local Git.

Now let's connect it to GitHub.

A remote repository is another copy of your Git repository, usually hosted online.

### Clone an existing repository

```bash
git clone https://github.com/username/project.git
```

This downloads the repository, including its Git history.

Example:

```bash
git clone https://github.com/DS-Line/ai-backend.git
```

### Check remote repositories

```bash
git remote -v
```

Example output:

```text
origin  https://github.com/username/project.git (fetch)

origin  https://github.com/username/project.git (push)
```

`origin` is simply the conventional name for the remote repository.

### Add a remote repository

If you initialized Git locally and want to connect it to GitHub:

```bash
git remote add origin https://github.com/username/project.git
```

### Push your code

```bash
git push origin main
```

This means:

- `git push`: Send local commits.
- `origin`: Target remote repository.
- `main`: Target branch.

For the first push of a new branch:

```bash
git push -u origin feature-login
```

`-u` sets the upstream tracking relationship.

After that, you can generally use:

```bash
git push
```

---

# 11. Git Pull vs Git Fetch

These two commands are important when collaborating.

### Git Fetch

```bash
git fetch origin
```

Downloads new commits and remote branch information.

However, it does NOT automatically merge those changes into your current branch.

Think of it as checking what has changed remotely.

### Git Pull

```bash
git pull
```

Downloads remote changes and integrates them into your current branch.

Conceptually:

```text
git pull = git fetch + integration
```

The integration is typically a merge, unless configured to rebase or fast-forward.

### Comparison

| Command | What it does |
|---|---|
| `git fetch` | Downloads remote changes |
| `git pull` | Downloads and integrates remote changes |
| `git push` | Uploads local commits |

### Example

Suppose your teammate pushes new code to GitHub.

You want to get that code.

```bash
git pull origin main
```

Now your local branch incorporates the latest remote changes.

---

# 12. Git Merge vs Git Rebase

Both are ways to integrate changes from different branches, but they work differently.

### Merge

Combines two lines of development and may create a merge commit.

```bash
git switch feature-login

git merge main
```

### Rebase

Takes your branch's commits and replays them on top of another branch.

```bash
git switch feature-login

git rebase main
```

### Visual difference

Before:

```text
        A---B  main
         \
          C---D  feature
```

After merge:

```text
        A---B-------M
         \         /
          C-------D
```

After rebase:

```text
        A---B---C'---D'  feature
```

The rebased commits are new commits with new identities.

### Key difference

| Merge | Rebase |
|---|---|
| Preserves existing branch history | Rewrites commit history |
| May create a merge commit | Creates new replayed commits |
| Good for preserving collaboration history | Useful for a cleaner linear history |
| Generally safe for shared branches | Avoid rebasing shared commits without team agreement |

**Rule:** Never casually rebase commits that other developers are already depending on.

---

# 13. Git Stash

Sometimes you're working on a feature, but suddenly need to switch branches.

Your changes aren't ready to commit.

What do you do?

Use `git stash`.

Stash temporarily stores your uncommitted changes so you can work on something else.

### Save changes

```bash
git stash
```

### See saved stashes

```bash
git stash list
```

### Restore the latest stash and remove it from the stash list

```bash
git stash pop
```

### Restore without removing it

```bash
git stash apply
```

### Remove a stash

```bash
git stash drop
```

### Stash with a description

```bash
git stash push -m "Login feature in progress"
```

### Example workflow

```text
Working on feature-login
        |
        v
Need to switch to bug-fix
        |
        v
git stash
        |
        v
git switch bug-fix
        |
        v
Fix the bug
        |
        v
git switch feature-login
        |
        v
git stash pop
```

---

# 14. Undoing Changes in Git

One of the most useful things to understand is how to undo mistakes.

### A. Discard unstaged changes in a file

```bash
git restore app.py
```

This restores the file to its staged version, or the last committed version if it isn't staged.

**Warning:** Your unstaged changes will be lost.

### B. Unstage a file

Suppose you accidentally staged a file.

```bash
git restore --staged app.py
```

This removes it from staging but keeps your actual changes.

### C. Undo the latest commit safely

```bash
git revert HEAD
```

This creates a new commit that reverses the changes introduced by the previous commit.

Useful when the commit has already been shared.

### D. Reset to a previous commit

```bash
git reset --soft HEAD~1
```

Moves the current branch back one commit but keeps changes staged.

```bash
git reset --mixed HEAD~1
```

Moves the branch back one commit and keeps changes unstaged.

```bash
git reset --hard HEAD~1
```

Moves the branch back and discards the associated changes.

**Warning:** `--hard` can permanently discard uncommitted work.

### E. Difference between reset and revert

| Reset | Revert |
|---|---|
| Moves branch history backwards | Creates a new reversing commit |
| Can rewrite history | Preserves existing history |
| Useful for local cleanup | Useful for shared history |

---

# 15. Understanding .gitignore

Not every file should be committed to Git.

Some files are generated automatically, while others contain sensitive information.

Examples:

- Python cache files
- Virtual environments
- Environment variables
- Logs
- Build files
- Temporary files

We use `.gitignore` to tell Git which untracked files to ignore.

### Example .gitignore

```gitignore
# Python
__pycache__/
*.pyc

# Virtual environments
venv/
.venv/

# Environment variables
.env
.env.local

# Logs
*.log

# IDE
.vscode/

# Node.js
node_modules/

# Build files
dist/
build/
```

### Why ignore .env?

An `.env` file may contain:

```env
DATABASE_PASSWORD=secret123
API_KEY=some-secret-key
```

You should not upload secrets to GitHub.

Instead, provide an example file:

```text
.env.example
```

Example:

```env
DATABASE_URL=
API_KEY=
```

Teammates can create their own `.env` files.

**Important:** `.gitignore` does not automatically stop tracking files that Git already tracks. You need to untrack them separately.

---

# 16. Viewing Git History and Differences

These commands help you understand what has changed.

### Check current status

```bash
git status
```

### View commit history

```bash
git log
```

### Compact commit history

```bash
git log --oneline
```

### View changes not yet staged

```bash
git diff
```

### View staged changes

```bash
git diff --staged
```

### Compare two branches

```bash
git diff main feature-login
```

### Show details of a commit

```bash
git show COMMIT_ID
```

### Example

```bash
git log --oneline
```

Output:

```text
a81c123 Add authentication
b72d234 Fix API error
c93e345 Initial project setup
```

Each commit has a unique identifier called a commit hash.

---

# 17. Pull Requests (PRs)

A Pull Request is a GitHub feature used for collaboration.

It allows developers to propose changes and request that their branch be merged into another branch.

### Typical Pull Request workflow

```text
              main
                |
                |
          Create branch
                |
                v
         feature-login
                |
                v
          Write code
                |
                v
         Commit changes
                |
                v
         Push to GitHub
                |
                v
        Create Pull Request
                |
                v
          Code Review
                |
                v
          Approval
                |
                v
          Merge into main
```

### Why do teams use PRs?

1. Code review before merging.
2. Catch bugs early.
3. Discuss implementation decisions.
4. Maintain code quality.
5. Keep track of what changed and why.

A PR is not a Git command. It is a feature provided by GitHub and other Git hosting platforms.

---

# 18. Fork vs Clone

These are different concepts.

### Clone

Creates a local copy of an existing repository on your computer.

```bash
git clone https://github.com/company/project.git
```

### Fork

Creates a separate copy of someone else's repository under your own GitHub account.

Example:

```text
Original Repository
       |
       v
Company/project
       |
       v
Fork
       |
       v
YourAccount/project
       |
       v
Clone to your computer
```

Forking is commonly used when contributing to open-source projects where you don't have direct write access.

For internal company projects, developers typically clone the company repository directly if they have permission.

---

# 19. Git Tags

Tags are used to mark specific points in Git history.

They are commonly used for software releases.

Example:

```bash
git tag v1.0.0
```

List tags:

```bash
git tag
```

Create an annotated tag:

```bash
git tag -a v1.0.0 -m "First release"
```

Push a tag:

```bash
git push origin v1.0.0
```

Tags are useful for identifying releases such as:

- v1.0.0
- v1.1.0
- v2.0.0

---

# 20. GitHub Authentication: HTTPS vs SSH

GitHub needs to verify your identity before allowing you to push to repositories.

Two common methods:

### HTTPS

Example:

```bash
git clone https://github.com/username/project.git
```

Authentication is handled through GitHub's supported credential methods, such as a personal access token or Git Credential Manager.

GitHub no longer accepts account passwords for Git operations over HTTPS.

### SSH

SSH uses a cryptographic key pair.

- Private key: Stays on your computer.
- Public key: Added to your GitHub account.

Generate a key:

```bash
ssh-keygen -t ed25519 -C "your@email.com"
```

Start the SSH agent and add your key (on Linux):

```bash
eval "$(ssh-agent -s)"

ssh-add ~/.ssh/id_ed25519
```

Display your public key:

```bash
cat ~/.ssh/id_ed25519.pub
```

Add the public key to GitHub under:

Settings → SSH and GPG keys.

Test the connection:

```bash
ssh -T git@github.com
```

SSH is commonly used for development environments where you regularly push and pull code.

**Never share your private SSH key.**

---

# 21. Working with Submodules

Sometimes a Git repository contains another Git repository inside it.

This is called a Git submodule.

Example:

```text
main-project/
│
├── backend/
├── frontend/
└── shared-library/  <-- Git submodule
```

The main repository tracks a specific commit of the submodule rather than storing all its files as ordinary tracked files.

Clone a repository with submodules:

```bash
git clone --recurse-submodules REPOSITORY_URL
```

If already cloned:

```bash
git submodule update --init --recursive
```

This is especially useful in projects that depend on separate repositories.

---

# 22. Common Git Commands – Quick Reference

| Command | Purpose |
|---|---|
| `git init` | Initialize repository |
| `git clone URL` | Clone repository |
| `git status` | Check current changes |
| `git add .` | Stage all changes |
| `git add file.py` | Stage a particular file |
| `git commit -m "message"` | Create commit |
| `git log --oneline` | View commit history |
| `git diff` | View unstaged changes |
| `git branch` | List branches |
| `git branch name` | Create branch |
| `git switch name` | Switch branch |
| `git switch -c name` | Create and switch branch |
| `git merge name` | Merge branch |
| `git rebase name` | Rebase branch |
| `git branch -d name` | Delete merged branch |
| `git fetch` | Download remote updates |
| `git pull` | Fetch and integrate changes |
| `git push` | Upload commits |
| `git remote -v` | View remotes |
| `git stash` | Temporarily save changes |
| `git stash pop` | Restore latest stash |
| `git restore file` | Discard unstaged changes |
| `git restore --staged file` | Unstage file |
| `git revert HEAD` | Reverse latest commit |
| `git reset --soft HEAD~1` | Undo commit, keep staged changes |
| `git tag` | List tags |
| `git show` | Show commit details |

---

# 23. Real-World Team Workflow

This is how you will typically work in a professional development team.

Suppose your supervisor assigns you a task:

**"Add a new API endpoint for retrieving customer information."**

### Step 1: Get the latest code

```bash
git switch main

git pull origin main
```

### Step 2: Create a feature branch

```bash
git switch -c feature/customer-api
```

### Step 3: Write your code

Modify the required files.

### Step 4: Check what changed

```bash
git status

git diff
```

### Step 5: Stage your changes

```bash
git add .
```

### Step 6: Commit

```bash
git commit -m "Add customer retrieval API"
```

### Step 7: Push your branch

```bash
git push -u origin feature/customer-api
```

### Step 8: Create a Pull Request

Go to GitHub and create a PR:

```text
Source: feature/customer-api

Target: main
```

### Step 9: Code review

Your teammates review your changes and provide feedback.

If changes are requested, modify your code, commit again, and push.

The PR updates automatically.

### Step 10: Merge

Once approved, the PR is merged into the target branch.

Your feature is now part of the main development line.

---

# 24. Important Git Best Practices

1. **Never work directly on main unless your team explicitly allows it.**

2. Always pull the latest changes before starting a new task.

3. Create separate branches for different features or bug fixes.

4. Write meaningful commit messages.

5. Make small, logical commits instead of one enormous commit.

6. Never commit passwords, API keys, tokens, or `.env` files.

7. Review your changes before committing.

8. Pull or fetch regularly to avoid falling too far behind the team.

9. Resolve merge conflicts carefully. Don't blindly accept one side.

10. Don't force-push to shared branches without understanding the consequences and getting team approval.

11. Follow your team's branch naming and PR conventions.

12. Don't use `git reset --hard` unless you're certain you don't need the discarded changes.

---

# 25. Things You Should Understand Before Calling Yourself Comfortable with Git

Use this as a learning checklist.

- [ ] Understand what Git and GitHub are.
- [ ] Understand working directory, staging area, and repository.
- [ ] Know how to initialize and clone repositories.
- [ ] Know how to add and commit changes.
- [ ] Understand branches and switching branches.
- [ ] Understand merging and resolving conflicts.
- [ ] Understand push, pull, and fetch.
- [ ] Understand merge vs rebase.
- [ ] Know how to use stash.
- [ ] Know how to undo changes safely.
- [ ] Understand `.gitignore`.
- [ ] Understand Pull Requests and code reviews.
- [ ] Know the difference between fork and clone.
- [ ] Understand basic Git authentication.

---

# 26. Questions to Ask During Your Git Session

These are useful questions for a professional development environment:

1. What branching strategy does our team follow? Git Flow, GitHub Flow, or something custom?

2. Do we create feature branches from `main` or a separate `develop` branch?

3. Do we prefer merge commits, squash merges, or rebasing when merging PRs?

4. What commit message convention do we follow?

5. Are Pull Requests mandatory before merging?

6. Do we have branch protection rules?

7. Should we rebase our feature branches before creating PRs?

8. How do we handle merge conflicts in our team?

9. Are there any rules around force-pushing?

10. How are Git submodules managed in our repositories?

---

# Final Mental Model

If you remember only one thing, remember this:

```text
Git helps you manage the history of your code.

WORKING DIRECTORY
      |
      | git add
      v
STAGING AREA
      |
      | git commit
      v
LOCAL REPOSITORY
      |
      | git push
      v
GITHUB (REMOTE REPOSITORY)
```

And when collaborating:

```text
Pull latest code
       |
Create a branch
       |
Write your code
       |
Stage and commit
       |
Push your branch
       |
Create Pull Request
       |
Code Review
       |
Merge
```

**The goal of Git isn't just to save code. It's to help multiple developers safely build and maintain the same software project.**
