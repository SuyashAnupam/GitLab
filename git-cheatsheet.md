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

## Working with remotes

| Task | Command |
| --- | --- |
| List remotes | `git remote -v` |
| Download changes without merging | `git fetch origin` |
| Download and merge changes | `git pull` |
| Compare your branch with the remote | `git log --oneline origin/main..HEAD` |
| Delete a remote branch | `git push origin --delete <branch>` |

## Finding things in history

| Task | Command |
| --- | --- |
| See who last changed each line | `git blame <file>` |
| Find commits that added or removed some text | `git log -S "text"` |
| Show one file's history, including renames | `git log --follow -- <file>` |
| Search commit messages | `git log --grep="word"` |
| Find lost commits | `git reflog` |

## Tagging releases

| Task | Command |
| --- | --- |
| List tags | `git tag` |
| Create a tag with a message | `git tag -a v1.0 -m "note"` |
| Show what a tag points to | `git show v1.0` |
| Push one tag | `git push origin v1.0` |
| Delete a local tag | `git tag -d v1.0` |
