# how to push this without messing up each other's branches

nothing from this folder was pushed. the fixed version is only on the local branch `m1-integration-local`.

## easiest way for M1

this is the safest option because the corrected files share the same loader, preprocessing and cli, so splitting the fixes again will just bring the merge conflicts back.

pick one teammate to run:

```powershell
git switch m1-integration-local
git status
git log --oneline --decorate -10
git push -u origin m1-integration-local
gh pr create --base main --head m1-integration-local --title "Integrate Milestone 1 baselines" --body "Merges regression, classification and clustering work and fixes the shared M1 pipeline."
```

then everyone reviews the PR and the repo owner merges it into `main` on github. do not use force push.

after it is merged, get the online commit sha with:

```powershell
git switch main
git pull --ff-only origin main
git rev-parse HEAD
```

put that sha in the readme where it says `Submitted online commit SHA` before making the actual submission zip. for the zip you send to teammates so they can push, keep the `.git` folder. for the final university submission zip, leave out `.git` and `.venv` but keep the source, data, report and outputs.

this does **not** erase anyone's work. the integration branch contains merge commits from `regression-temp`, `Classification-temp` and `clustering`, so the original authors and commits are still visible in the history.

## after the M1 integration is merged

each person updates their own branch before doing more work:

```powershell
git fetch origin
git switch YOUR-BRANCH-NAME
git merge origin/main
```

use one of these for `YOUR-BRANCH-NAME`:

- regression person: `regression-temp`
- classification person: `Classification-temp`
- clustering people: `clustering`

after changing only your part:

```powershell
git status
git add THE-FILES-YOU-ACTUALLY-CHANGED
git commit -m "short message saying what you did"
git push origin YOUR-BRANCH-NAME
```

then open a PR from that branch to `main`. always check `git status` and the PR file list before merging. do not run `git add .` if there are files from somebody else's task.

## who owns what after this

- regression: `src/regression/` and regression result files
- classification: `src/classification/` and classification result files
- clustering: `src/clustering/` and clustering result/profile/PCA files
- shared files (`main.py`, `src/data/`, `src/features/`, `src/preprocessing/`, README and report): talk in the group before editing because every task uses them

for the final project, each person should keep making real commits on their own branch instead of sending one person a finished folder at the end. that is what lets the github history prove the contributions.
