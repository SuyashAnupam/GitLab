# Git cheat sheet

| Task | Command |
| --- | --- |
| See what changed | `git status` |
| Stage a file | `git add <file>` |
| Commit staged changes | `git commit -m "message"` |
| Create and switch to a branch | `git switch -c <branch>` |
| Merge a branch into the current one | `git merge <branch>` |
| View history as a graph | `git log --oneline --graph --all` |
| Unstage a file | `git restore --staged <file>` |
| Undo a pushed commit safely | `git revert <commit>` |
| Push a new branch | `git push -u origin <branch>` |

## Setting work aside

| Task | Command |
| --- | --- |
| Stash uncommitted changes | `git stash push -m "note"` |
| List stashes | `git stash list` |
| Bring back the latest stash | `git stash pop` |
| See what a stash contains | `git stash show -p` |
