# Checks

The check recipes here are part of `just check`, which CI's `check-and-build` job runs, and the fix recipes are part of `just fix`.
See [AGENTS.md](../../AGENTS.md#commands) for `just check`, `just fix`, ruff, mypy and pyright.

`just just-fmt-check` fails unless the `justfile` is formatted as `just --fmt` formats it, and `just just-fmt` (part of `just fix`) formats it.
`just whitespace-check` fails on trailing whitespace, a leading blank line or a missing or extra final newline in any Git-tracked text file.
`just doubled-spaces-check` fails on doubled spaces between words in `AGENTS.md`, `README.md` and `docs/**/*.md` prose, and `just doubled-spaces-fix` (part of `just fix`) collapses them.
`just links-check` fails on a relative link in `AGENTS.md`, `README.md` or `docs/**/*.md` to a file or heading that doesn't exist.
`just check-workflows` fails unless the workflows that repoutils makes standard exist under their standard file names and `name`s.
They must also use repoutils' actions for their jobs (see repoutils' `docs/checks.md`).
It also requires every workflow to set `PYTHONUNBUFFERED: "1"` in a top-level `env` block, so Python steps' output reaches the log as it's printed.
It requires `ci.yml`'s top-level `concurrency` too, which cancels a PR's earlier CI run when a new commit is pushed.
Each `master` commit's run still finishes.
Every workflow must set a top-level `permissions: {}`, so each job gets only the permissions it names.
`.github/jactionlint.yaml` must be repoutils' standard copy.
`just check-dependabot` fails unless `.github/dependabot.yml` has repoutils' standard updates, labels, ignores and groups (see repoutils' `docs/dependabot.md`).
`just check-build-hooks` fails unless `pyproject.toml` enables repoutils' hatchling hooks, as the `pypi-publication` feature requires.
Those are the `repoutils-build-info` build hook and the `repoutils-readme` metadata hook.
The readme hook makes the package's description from `README.md`, pointing its relative links at the release's tag on GitHub so they work on PyPI.
`just check-repoutils-group` fails unless `pyproject.toml` has the `repoutils` dependency group and the `dev` group includes it.
`just check-labels` fails unless `pyproject.toml`'s `[[tool.repoutils.labels]]` defines the labels repoutils needs, such as `upgrade:repoutils`.
A standard workflow or action left out on purpose goes in `pyproject.toml`'s `[tool.repoutils.workflows]`, which exolot doesn't need today.
`just check-justfile` checks that the justfile has repoutils' standard recipes and that `check`, `fix`, `ci` and `patch-coverage` reach the standard ones.
A recipe or dependency exolot leaves out on purpose goes in `pyproject.toml`'s `[tool.repoutils.justfile]`, which exolot doesn't need today.
Every `just` run first runs `repoutils git-config-setup` (with `uv run --frozen`, so a stale `uv.lock` is left for `just lock-check` to catch) to point the checkout's `blame.ignoreRevsFile` at `.git-blame-ignore-revs`, so `git blame` skips the commits listed there (none yet).
`just blame-ignore-revs-check` fails unless each entry is a full hash of a commit in the history of `$BLAME_IGNORE_REVS_TARGET`, or when that's unset, of a PR's base branch on a PR and of `HEAD` elsewhere.
A PR's own commits don't count under the default target, as they're lost when it's squash-merged.
List a commit there only once it's on `master`.
`just prose-check` checks `AGENTS.md`, `README.md` and `docs/**/*.md` for long, clause-heavy sentences or too many short ones.
`just lock-platforms-check` fails if `uv.lock` has wheels for platforms outside `[tool.uv] environments`.
Those are macOS, Linux x86_64 and aarch64, and Windows x86_64, where CI runs.
`just requirements-check` fails if a dependency's minimum in `pyproject.toml` isn't the version `uv.lock` locks.
`just requirements-fix` (part of `just fix`) raises the minimums to match and re-locks, as `uv.lock` records them.
`just lint-workflows` runs `jactionlint` over the workflows and `.github/dependabot.yml` with the rules `.github/jactionlint.yaml` turns on.
It shellchecks their `run:` steps only when `shellcheck` is on your `PATH`, as on GitHub's Ubuntu runners.
Otherwise it prints a note and skips them.
The standard config uses jactionlint's `default` profile, which adds security and policy rules.
Among them, `missing-timeout` needs every job to set `timeout-minutes`.
Skip a finding that is by design with an inline `# jactionlint ignore=<rule>` comment that gives the reason.
The `issue_comment` workflows do so for `dangerous-triggers`.
`just duplicate-code-check` runs pylint's duplicate-code check over `src` and `tests` through `repoutils check-duplicate-code`.
It fails on a copied block of more than `[tool.repoutils.duplicate-code]`'s `min-similarity-lines`, which is a ratchet: lower it when a refactor removes copies, and never raise it to let a new one in.
If a new copy fails the check and removing it would make the code worse, wrap it in `# pylint: disable=duplicate-code` and `# pylint: enable=duplicate-code` instead.
`just check-agents-md` fails if `AGENTS.md` is over the 32,768 bytes that Codex reads.
Every `actions/checkout` step sets `persist-credentials` to `false`, or to `true` only in a job that pushes with the checkout's token (with a comment saying so).
`just check-checkout-credentials` fails on any step that doesn't.
jactionlint's `artipacked` rule can't enforce this because it skips checkout v6 and later, which still leave the token readable by every later step.
