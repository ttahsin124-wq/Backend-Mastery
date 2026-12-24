# 04 · Terminal, Linux and Git

> **In one minute:** Servers usually have no mouse and no desktop. You control them by typing. Git remembers every version of your code and lets people work together.

<details><summary><b>বাংলায় সহজ করে</b></summary>

Server এ সাধারণত mouse থাকে না, তাই command লিখে কাজ করতে হয়। **Git** হলো তোমার code এর time machine: প্রতিটি commit একটা ছবি, যেখানে পরে ফিরে যাওয়া যায়। **Branch** হলো আলাদা খাতায় চেষ্টা করা, ভালো হলে মূল খাতায় মেলানো (merge)।

পাসওয়ার্ড বা API key কখনো commit কোরো না। ভুলে করে ফেললে শুধু ফাইল মুছলে হবে না, কারণ history তে থেকে যায়। সাথে সাথে key টা বদলে ফেলো।
</details>

## The commands you need

```bash
pwd                      # where am I?
ls -la                   # what is here, including hidden files
cd folder                # go there        (cd .. = go up)
mkdir -p a/b             # make folders
cp a b ; mv a b          # copy ; move or rename
rm file                  # delete (there is no recycle bin!)
cat file ; less file     # show ; scroll (q to quit)
tail -f app.log          # watch a log live
grep -rn "TODO" .        # search text in files
```

**Looking at a running server**

```bash
ps aux | grep python     # which processes run?
kill <pid>               # ask politely to stop (SIGTERM)
kill -9 <pid>            # force (SIGKILL): last choice, no cleanup
df -h ; free -h ; top    # disk ; memory ; CPU
ss -tlnp                 # which ports are listening?
ssh user@server          # log in to another computer
```

**Permissions.** `chmod 600 key.pem` means only the owner can read and write. SSH refuses keys that others can read.

**Environment variables** are settings given to a program from outside: `export DATABASE_URL=...`. Lesson 21 uses them a lot.

## Git in ten commands

```bash
git init                       # start tracking this folder
git status                     # what changed?
git add file.py                # choose what goes in the next snapshot
git commit -m "Add login"      # save the snapshot
git log --oneline              # history
git switch -c feature/login    # new branch
git switch main                # go back
git merge feature/login        # bring the work in
git pull ; git push            # download ; upload
git diff                       # exact line changes
```

```mermaid
gitGraph
    commit id: "start"
    branch feature/login
    commit id: "form"
    commit id: "check password"
    checkout main
    merge feature/login
    commit id: "release"
```

**Normal team flow:** branch → commit → push → open a **pull request** → someone reviews → tests pass → merge.

**Good commit messages** complete the sentence "This commit will…": *"Reject expired tokens"*, not *"fix"*.

## Undo

| Situation | Command |
|---|---|
| Throw away changes to a file | `git restore file.py` (you lose them) |
| Unstage a file | `git restore --staged file.py` |
| Fix the last commit, not pushed yet | `git commit --amend` |
| Undo a commit that is already pushed | `git revert <hash>` |

## Never commit secrets

Put `.env` in `.gitignore` before your first commit. If a password or key reaches GitHub, **change that key immediately**. Deleting the file isn't enough, because it stays in the history, and bots scan public repositories for keys.

## Exercise

Create a repository, make a branch, change one line there and a different version of the same line on `main`, then merge. You will get a **conflict**. Resolve it. Do it now while nothing is at stake.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-04)

## Check yourself

1. What is the difference between `kill` and `kill -9`?
2. You pushed an API key by accident. What do you do first?

<details><summary>Answers</summary>

1. `kill` asks the program to stop so it can clean up. `kill -9` ends it at once with no cleanup.
2. Revoke or rotate the key at the provider. Clean the history afterwards.
</details>

**Next:** [Part 1 · 05 · HTTP](../../part-1-http-and-apis/05-http/README.md)
