# Comment commands

## `/autofix`

A PR comment that is `/autofix` runs `just fix` on the PR's branch and pushes the result with the `AUTOFIX_TOKEN` secret.
Only the repository's owner can run it (or a member, were it an organization's repository).
A `---` footer may follow the command.
It works only on an open PR from this repository.
`autofix-comment.yml` dispatches `fix.yml` (PR Fixes) on the PR's branch.
`fix.yml` merges the base branch in, runs `just fix` with no secrets and a read-only `GITHUB_TOKEN`, and uploads its commits as a Git bundle.
Then `fix-push.yml` (PR Fixes Push) always runs from `master` and executes no code from the branch.
It checks that the bundle only adds commits to the branch and pushes them with repoutils' `autofix-resolve` and `push-bundle` actions.
`autofix-comment.yml`'s `autofix-start` action (`repoutils autofix`) waits for the fix run and dispatches `fix-push.yml` itself, as a run dispatched with a `GITHUB_TOKEN` starts no `workflow_run` workflow.
A `workflow_run` trigger covers a fix run that a person starts by hand (Actions → PR Fixes → Run workflow, on the PR's branch).
`autofix-comment.yml` passes the PR's number to `fix.yml`, which puts it in the run's name because GitHub's API gives a run's name but not its inputs.
`fix-push.yml` reads the number from there, so a branch with several open PRs against different bases fixes the one commented on.
A fix run started by hand without a number needs the branch to have exactly one open PR in this repository.
`repoutils autofix <PR>` starts a fix run as the comment does.
It's for a client that can't post the comment as it is, such as Claude Code on the web.
It finds the push run by `fix-push.yml`'s run name, which names the fix run.
Each `/autofix` reports its outcome (success or failure) in a new PR comment, which notifies the PR's subscribers as an edit wouldn't.
It hides the earlier reports as outdated.
GitHub won't start the branch's `fix.yml` while the branch's `actions.lock` doesn't list every action it uses.
When that happens, `autofix-comment.yml`'s `relock` job (repoutils' `autofix-relock` action) relocks the branch with no write-capable token and runs nothing from the branch.
Its `retry` job then has `fix-push.yml` push that relock (a single commit that changes only `actions.lock`) and starts PR Fixes again on the new head.
The fix runs on the branch rather than on `master` because code in a run can write to the Actions cache of the run's branch.
If it ran on `master`, the branch's code could plant cache entries that `master`'s jobs would restore.
`AUTOFIX_TOKEN` is a fine-grained token with only contents and workflows write on this repository, so its push triggers CI (unlike a `GITHUB_TOKEN` push).
It needs workflows write to push `.github/workflows/actions.lock`, which `just fix` regenerates.
`fix-push.yml` checks that the bundle holds at most a merge of the base branch and one commit of fixes.
That commit may change nothing under `.github/workflows` except `actions.lock`.
The merge may have conflicts only in the paths that `repoutils autofix merge` resolves, such as `uv.lock` (`push-bundle`'s `allow-autofix-conflicts`).
`AUTOFIX_TOKEN` lives in the `autofix` environment, which only `master` can deploy to, as with `release`.
A branch that predates `fix.yml` has to merge `master` in before `/autofix` can run on it.
