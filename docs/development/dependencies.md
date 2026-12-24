# Dependency updates

Dependabot bumps the actions weekly with a 7-day cooldown and regenerates the lockfile entries in the same PR.
Its `actions` group (`group-by: dependency-name`) bumps an action in `/` and `/.github/actions/*` in one PR rather than one per directory.
Dependabot still splits a bump whose directories have incompatible constraints.
It can leave a stale entry behind, failing `actions-lock-check`, and nothing fixes its github-actions PRs automatically.
Comment `/autofix` (see [Comment commands](comment-commands.md)) on such a PR to relock it.
It bumps the dev dependencies in `uv.lock` weekly too, using its own uv.
Dependabot's uv can write `uv.lock` in a newer format than the pinned uv, churning lines unrelated to the bump.
On Dependabot's uv PRs, `ci.yml`'s `dependabot-fix` job runs repoutils' `dependabot-fix` action, which runs `repoutils dependabot-relock origin/<base>`.
It restores the merge base's `uv.lock` and re-locks it with the pinned uv.
That upgrades only the packages Dependabot bumped, to exactly the versions it chose.
If that fails or locks other versions, the job fails and Dependabot's `uv.lock` stays.
Dependabot also leaves `pyproject.toml`'s minimums as they were, which fails `requirements-check`, so the action then raises them as `just requirements-fix` does and re-locks.
`dependabot-fix` runs the branch's code with a read-only token and uploads its commit as a Git bundle.
Then `dependabot-push`, which runs nothing from the branch, checks the bundle with repoutils' `push-bundle` action.
It must be one commit on the PR head that changes only `pyproject.toml` and `uv.lock`.
It pushes that commit with the `DEPENDABOT_FIX_TOKEN` Dependabot secret (a fine-grained token with only contents write on this repository) so the push triggers CI.
When `dependabot-fix` makes a commit, the `test` and `coverage` jobs skip, and so does `check-and-build` once `dependabot-push` has pushed it, as the new head's own run tests it.

`bump-uv.yml` splits its work across two jobs so no job runs the new uv alongside a write-capable token.
Its `bump` job re-locks `uv.lock` with a read-only `GITHUB_TOKEN` and `enable-cache: false`, and its `push` job runs no uv and opens the PR with `UV_BUMP_TOKEN`.
`UV_BUMP_TOKEN` is a fine-grained token on this repository with contents, pull requests and workflows write.
It lives in the `uv-bump` environment, which only `master` can deploy to.
That environment is kept apart from `release` and `autofix`, so each job gets only the token it needs.
`bump-just.yml` has one job, which runs only repoutils' `just-bump` action and opens the PR with `JUST_BUMP_TOKEN`, a fine-grained token on this repository with contents, pull requests and workflows write.
It lives in the `just-bump` environment, which only `master` can deploy to.
The Dependabot merge workflow (`dependabot-merge.yml`, run by hand from `master`) runs `repoutils dependabot-merge` through repoutils' `dependabot-merge` action.
It syncs the open Dependabot PRs with `master` and squash-merges them one at a time.
It skips any with a conflict, an unresolved review thread or a failed check.
It stops if a check on `master`'s latest commit fails, and its `dry-run` input merges nothing.
It uses `DEPENDABOT_MERGE_TOKEN`, a fine-grained token on this repository with contents, pull requests, workflows and actions write.
That token lives in the `dependabot-merge` environment, which only `master` can deploy to, kept apart from the others as it can merge into `master`.
It isn't the `GITHUB_TOKEN`, which can't get workflows write.
A merge made with the `GITHUB_TOKEN` would also start no CI (nor a release) on `master`.
