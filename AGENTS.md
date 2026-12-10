# AGENTS.md

Notes for AI coding agents (and humans) working on exolot.
See `README.md` for what exolot does, how it works and how to run the tests.

This file and `README.md` are written one sentence per line rather than wrapped at a fixed width.
`just sentence-per-line-check` (part of `just check`) enforces that formatting.
`README.md` names no minimum versions of development tools such as uv and just, as each bump would leave them stale.

## Commands

CI (`.github/workflows/ci.yml`) calls the `justfile`'s recipes rather than running commands inline.
Run `just ci` before opening a PR to run everything CI runs.
`just check` runs every check without fixing anything or running tests.
`just fix` applies every autofix, and `just --list` shows the individual recipes.
`just check` and `just fix` both need `gh` logged in with the gh-actions-lock extension for `actions-lock-check` and `actions-lock` (see below).
Whatever `just fix` fixes, `just check` checks.
`just mypy` (part of `just check`) type-checks `src` and `tests` with mypy in strict mode (`pyproject.toml`'s `[tool.mypy]`).
All new code (tests included) needs full type annotations.
Test functions return `-> None`, and pytest's fixtures are `tmp_path: Path`, `monkeypatch: pytest.MonkeyPatch`, `capsys: pytest.CaptureFixture[str]` and `caplog: pytest.LogCaptureFixture`.
A method that overrides one in a base class needs `@override` (mypy's `explicit-override`, pyright's `reportImplicitOverride`).
`just pyright` (part of `just check`) type-checks the same code with pyright in strict mode (`[tool.pyright]`).
It's a second opinion, as it catches some things mypy doesn't.
The `pyright` package bundles pyright itself, and its `nodeenv` dependency downloads nothing when installed (`uv sync` fetches no Node.js).
Only running `just pyright` (or `just check`) on a machine with no `node` on its `PATH` downloads Node.js into `~/.cache/pyright-python/nodeenv` on the first run and reuses it after that.
`just lint` (part of `just check`) runs ruff with `--no-cache` and fails on any warning ruff prints (such as an invalid `noqa` directive) as well as on its findings.
ruff itself prints its warnings without failing on them, and gives them only for files it reparses.
`just whitespace-check` (part of `just check`) fails on trailing whitespace, a leading blank line or a missing or extra final newline in any Git-tracked text file.
`just doubled-spaces-check` (part of `just check`) fails on doubled spaces between words in `AGENTS.md` and `README.md` prose, and `just doubled-spaces-fix` (part of `just fix`) collapses them.
`just links-check` (part of `just check`) fails on a relative link in `AGENTS.md` or `README.md` to a file or heading that doesn't exist.
`just check-workflows` (part of `just check`) fails unless the workflows that repoutils makes standard exist under their standard file names and `name`s and use repoutils' actions for their jobs (see repoutils' `docs/checks.md`).
It also requires every workflow to set `PYTHONUNBUFFERED: "1"` in a top-level `env` block, so Python steps' output reaches the log as it's printed.
It requires `ci.yml`'s top-level `concurrency` too, which cancels a PR's earlier CI run when a new commit is pushed, while each `master` commit's run still finishes.
`just check-dependabot` (part of `just check`) fails unless `.github/dependabot.yml` has repoutils' standard updates, labels, ignores and groups (see repoutils' `docs/dependabot.md`).
`just check-build-hooks` (part of `just check`) fails unless `pyproject.toml` enables repoutils' hatchling hooks, as the `pypi-publication` feature requires.
Those are the `repoutils-build-info` build hook and the `repoutils-readme` metadata hook.
The readme hook makes the package's description from `README.md`, pointing its relative links at the release's tag on GitHub so they work on PyPI.
A standard workflow or action left out on purpose goes in `pyproject.toml`'s `[tool.repoutils.workflows]`, which exolot doesn't need today.
`just check-justfile` (part of `just check`) checks that the justfile has repoutils' standard recipes and that `check`, `fix`, `ci` and `patch-coverage` reach the standard ones.
A recipe or dependency exolot leaves out on purpose goes in `pyproject.toml`'s `[tool.repoutils.justfile]`, which exolot doesn't need today.
Every `just` run first runs `repoutils git-config-setup` to point the checkout's `blame.ignoreRevsFile` at `.git-blame-ignore-revs`, so `git blame` skips the commits listed there (none yet).
`just blame-ignore-revs-check` (part of `just check`) fails unless each entry is a full hash of a commit in the history of `$BLAME_IGNORE_REVS_TARGET` (or of `HEAD` when unset).
On PRs, CI sets that variable to the base branch because a PR's own commits are lost when it's squash-merged.
List a commit there only once it's on `master`.
`just prose-check` (part of `just check`) checks `AGENTS.md` and `README.md` for long, clause-heavy sentences or too many short ones.
`just lock-platforms-check` (part of `just check`) fails if `uv.lock` has wheels for platforms outside `[tool.uv] environments` (macOS, Linux x86_64 and aarch64, and Windows x86_64, where CI runs).
`just requirements-check` (part of `just check`) fails if a dependency's minimum in `pyproject.toml` isn't the version `uv.lock` locks, and `just requirements-fix` (part of `just fix`) raises the minimums to match.
`just lint-workflows` (part of `just check`) runs `jactionlint` over the workflows and `.github/dependabot.yml` with the rules `.github/jactionlint.yaml` turns on.
It shellchecks their `run:` steps only when `shellcheck` is on your `PATH` (as on GitHub's Ubuntu runners), and otherwise prints a note and skips them.
Before opening a PR, also run `just patch-coverage`.
It runs `just coverage` (tests with a coverage report and `coverage.xml`) and reports which changed lines since `origin/master` the tests miss.
Pass another base as its first argument when needed, e.g. `just patch-coverage origin/some-branch`.
Cover the changed lines it reports where a test is worth it.
CI's coverage job shows total and patch coverage in its job summary on every push and PR (on `master`, the patch is the commit's own change).
Its `post-coverage-status` job posts them as the `coverage/project` and `coverage/patch` commit statuses (always `success`) on `master`'s commits and on non-Dependabot PRs from this repository.
That gives `master`'s statuses a history of coverage.
On those PRs, its `post-patch-coverage` job also posts the patch coverage report as a PR comment (repoutils' `post-patch-coverage` action).
The report includes the project's coverage and its change from the base commit's `coverage/project` status.
The comment warns without failing anything when a PR drops total coverage by more than 2 points or leaves patch coverage more than 1 point below the base's total.
`[tool.repoutils.coverage]` can change both thresholds.
The base's CI may still be running when a PR's coverage is ready, so the coverage job first runs `just wait-for-base-coverage`, which waits up to 10 minutes for the base's `coverage/project` status and gives up with a warning rather than a failure.
`just ci` leaves out CI's `integration` job (`just integration`), which runs the end-to-end tests and downloads the ~250 MB language server.
Run `just integration` yourself when you change how exolot talks to the server or unpacks it.
CI pins its tools.
Most jobs install both with repoutils' `setup-uv-just` action, whose `uv-version` input is the minimum in `pyproject.toml`'s `[tool.uv] required-version` and whose `just-version` is the `justfile`'s `minimum-version`.
Every other `setup-uv` step sets `version` and every `setup-just` step sets `just-version` to the same pins.
`.python-version` names an exact Python patch release, while the test matrix overrides it with each minor version.
The Bump uv workflow (`bump-uv.yml`) runs weekly after Dependabot's uv run and opens a PR bumping uv's minimum, every workflow's pin and `uv.lock` to Dependabot's uv version.
To upgrade uv by hand or to upgrade just, change the minimum and every workflow's pin together.
`just check-pins` (part of `just check`) checks both and fails if they differ.
repoutils' `prepare-publish` action (see below) takes the same pins as its `uv-version` and `just-version` inputs, and its `build-dist` action takes the uv pin as its `uv-version`, which `just check-pins` checks too.
Every `actions/checkout` step sets `persist-credentials` to `false`, or to `true` only in a job that pushes with the checkout's token (with a comment saying so).
`just check-checkout-credentials` (part of `just check`) fails on any step that doesn't.
jactionlint's `artipacked` rule can't enforce this because it skips checkout v6 and later, which still leave the token readable by every later step.
Workflows name every action by its full version tag (`uses: actions/checkout@v7.0.1`).
`.github/workflows/actions.lock` pins each action (including transitive ones used by repoutils' composite actions) to a commit with its repository's IDs.
That keeps a moved tag or a renamed and re-created repository from changing the code that runs.
It's generated by GitHub's [`gh actions-lock`](https://github.com/github/gh-actions-lock) extension (`gh extension install github/gh-actions-lock --pin v0.4.1`) and must never be edited by hand.
After changing any `uses:`, run `just actions-lock` (part of `just fix`), which runs `repoutils actions-lock` to update the lockfile.
`repoutils actions-lock` runs `gh actions-lock`, verifies the result, and relocks with `gh actions-lock --relock` if verification fails.
It narrows a partial version (`@v7`) to the newest full tag (`@v7.0.1`) when it first pins it, so name full tags.
exolot's only composite action is `analyze` (`.github/actions/analyze`), which downstream projects use to run exolot for a PR comment (see README.md's "Pull request comments"), and it uses repoutils' for the rest (see below).
`gh actions-lock` needs GitHub's GraphQL API, which Claude Code sessions can't reach.
In those sessions `just check` fails at `actions-lock-check` and `just fix` fails at its last step, `actions-lock` (after its other fixes have run).
Run the other recipes `check` lists instead.
In those sessions, after a `uses:` change, open the PR as a draft and comment `/autofix` (see below) to relock in Actions and push the result.
`just actions-lock-check` (part of `just check`) runs `gh actions-lock --verify` and fails if the lockfile is missing an action or a locked commit no longer verifies upstream.
In CI it runs in `check-and-build` (the `build` job, named apart from `attestations.yml`'s `build` job) with `GITHUB_TOKEN` (`contents: read`).
`check-and-build` is the only required check and also waits on `test`, failing unless `test` succeeded, so a failure blocks merging.
It runs even when `test` fails, because a job skipped due to a failed dependency would count as passing.
`check-and-build` and `fix.yml` install the extension with repoutils' `install-gh-actions-lock` action.
That action downloads the `linux-amd64` release binary of the version its `install.sh` pins, checks its SHA-256 and installs it as a local extension.
`gh extension install --pin` isn't used there because it takes only a release tag for a precompiled extension.
When a repoutils release changes that version, change the `--pin` version in the install command above to match.
Dependabot bumps the actions weekly with a 7-day cooldown and regenerates the lockfile entries in the same PR.
Its `actions` group (`group-by: dependency-name`) bumps an action in `/` and `/.github/actions/*` in one PR rather than one per directory.
Dependabot still splits a bump whose directories have incompatible constraints.
It can leave a stale entry behind, failing `actions-lock-check`, and nothing fixes its github-actions PRs automatically, so comment `/autofix` (see below) on such a PR to relock it.
It bumps the dev dependencies in `uv.lock` weekly too, using its own uv.
Dependabot's uv can write `uv.lock` in a newer format than the pinned uv, churning lines unrelated to the bump.
On Dependabot's uv PRs, `ci.yml`'s `dependabot-fix` job runs repoutils' `dependabot-fix` action, which runs `repoutils dependabot-relock origin/<base>`.
It restores the merge base's `uv.lock` and re-locks it with the pinned uv, upgrading only the packages Dependabot bumped, to exactly the versions it chose.
If that fails or locks other versions, the job fails and Dependabot's `uv.lock` stays.
Dependabot also leaves `pyproject.toml`'s minimums as they were, which fails `requirements-check`, so the action then raises them as `just requirements-fix` does and re-locks.
`dependabot-fix` runs the branch's code with a read-only token and uploads its commit as a Git bundle.
Then `dependabot-push` (which runs nothing from the branch) uses repoutils' `push-bundle` action to check that the bundle is one commit on the PR head changing only `pyproject.toml` and `uv.lock`.
It pushes that commit with the `DEPENDABOT_FIX_TOKEN` Dependabot secret (a fine-grained token with only contents write on this repository) so the push triggers CI.
When you add a step to CI, add it as a recipe and include it in `check`, `fix` or `ci` as fits so `just ci` keeps matching CI.
GitHub's API doesn't serve step summaries, so every job that writes one also uploads it as an artifact that `gh run download <run> --pattern 'step-summaries-*'` can fetch.
A step that writes to `$GITHUB_STEP_SUMMARY` (itself or through a command such as `just patch-coverage-post`) starts with a `trap` that copies that file to `$RUNNER_TEMP/step-summaries/<name>.md` when the step exits.
The trap copies it even when the step fails, keeping a failed step's summary as well.
The job's last step (`Upload the step summaries`) uploads that directory as the artifact `step-summaries-${{ github.job }}` with `if: always()` and `if-no-files-found: ignore`.
Copy both from an existing job, such as `coverage` in `ci.yml`.
A matrix job adds its matrix values to the artifact's name, as each artifact in a run needs its own name.

## repoutils

The repository checks and CI helpers come from [repoutils](https://github.com/sjktools/repoutils), a dev dependency in its own `repoutils` dependency group.
It's configured in `pyproject.toml`'s `[tool.repoutils]`.
See repoutils' README for each command.
Recipes that only check run `uv run repoutils <command>`.
Recipes that CI runs with a write-capable token or `id-token: write` (posting PR comments and commit statuses, `check-attestations`) use the justfile's `repoutils` variable (`uv run --project <the justfile's directory> --only-group repoutils repoutils`).
That command installs only repoutils (hash-checked against `uv.lock`) and doesn't build or install exolot.
repoutils also has composite actions that the workflows use as `uses: sjktools/repoutils/.github/actions/<action>@v<version>`.
Each runs one repoutils command from the action's own commit with the runner's `python3` and installs nothing, except where noted:

- `autofix-start`, `autofix-relock`, `autofix-check`, `autofix-merge`, `autofix-resolve` and `push-bundle` for `/autofix` (see below), and `dependabot-fix` and `push-bundle` for the Dependabot jobs.
- `post-comment` for `fix-push.yml`'s report and the Claude workflows' self-test reports.
- `testpypi-dispatch` for `/testpypi`, `bump-version` for the Bump Version workflow and `release-tag` for `ci.yml`'s `release` job.
- `post-patch-coverage`, `post-coverage-status`, `long-files` and `added-strings` for the `ci.yml` jobs of those names.
- `github-releases-bump` for the Bump GitHub releases workflow (`bump-github-releases.yml`).
- `uv-bump` and `uv-bump-push` for the Bump uv workflow (`bump-uv.yml`).
- `inspect-secrets` for the Inspect Secrets workflow and `claude-route` for the Claude workflows' `route` jobs.
- `secrets-environments` for the Inspect Secrets and Export Secrets workflows' `plan` jobs.
- `export-secrets` for that workflow's export jobs and `export-secrets-test` for `ci.yml`'s `secrets-export` job, which install only age.
- `build-dist` and `prepare-publish` for the publish workflow and `attestations.yml`, and `install-gh-actions-lock` (see above).
- `setup-uv-just`, which installs uv and just (see above) and optionally runs `just sync`.
- `dependabot-merge` for the Dependabot merge workflow (`dependabot-merge.yml`).

`post-comment` and `autofix-start` read `comment-prefix` from `pyproject.toml`, so their jobs check out that file first unless the job already has a checkout.
`just check-pins` checks that `actions.lock` locks every repoutils action at the commit the locked repoutils package was built from, so the actions' `@v<version>` and `uv.lock`'s repoutils move together.
It also checks that the README's repoutils action references name the locked version, and `just pins-fix` (part of `just fix`) updates them.
repoutils' Bump downstream workflow opens a PR here that moves both at each repoutils release, so `.github/dependabot.yml` tells Dependabot to ignore repoutils in both ecosystems.
The jobs that post comments and commit statuses (`post-patch-coverage`, `post-coverage-status`, `post-self-analysis`, `long-files` and `added-strings`) run none of the PR's checked-out files beside their write-capable token.
All but `post-self-analysis` run repoutils' actions, which install nothing.
`post-patch-coverage` and `post-coverage-status` check out the PR's base commit and read its settings.
`post-self-analysis` checks out the base commit too, so a PR's changes to the justfile, `pyproject.toml` or `uv.lock` take effect only once it merges.
The workflow file itself still comes from the PR, as in any `pull_request` run, so these jobs only post on PRs from this repository.
The `long-files` and `added-strings` actions check out the PR's head into `head/` as data only.
That checkout's `pyproject.toml` is read as data, so a PR's changes to `[tool.repoutils]`'s report settings apply to its own reports.
`comment-prefix = "exolot"` keeps the PR comments' hidden markers as they were before repoutils (`<!-- exolot-patch-coverage -->`, `<!-- exolot-self-analysis -->`).
`[tool.repoutils.secrets]` lists the secrets the workflows use.
`just secrets-workflows-check` (part of `just check`) fails if a workflow starts or stops using a secret without updating that list, and `just variables-workflows-check` does the same for Actions variables.

## Long files and added suppressions

Two more reports are for information only.
What they find never fails anything, though an error running one (a bad setting, a failed git command or a failed GitHub request) still does.
`just long-files` lists the Python files over `[tool.repoutils.long-files]`' limit of 500 lines, with the ones changed since `origin/master` first.
Split a long file only where that makes the code better, as the report's policy says.
A long file that is one cohesive unit can stay as it is.
`just added-strings` lists the `NOSONAR`, `# noqa` and `# type: ignore` comments added since `origin/master` (`[tool.repoutils.added-strings]` configures them), making the rule against suppressing findings below easy to check.
Its regexes match only a comment rather than a string or test data naming one, and `tests/test_added_strings.py` checks them.
Both recipes are `[no-cd]` and report on the working tree they're run in.
Both take `--post <PR>` to post the report as a PR comment that later runs edit in place.
CI's `long-files` job (on PRs and `master`) and `added-strings` job (on PRs) write their reports to the job summary.
On non-Dependabot PRs from this repository, they also post them as PR comments, while neither posts a first comment when it has nothing to report.
Keep each added suppression that's actually needed, with no reply or explanation, and remove the rest.

## `/autofix`

A PR comment that is `/autofix` from the repository's owner (or a member, were it an organization's repository) runs `just fix` on the PR's branch and pushes the result with the `AUTOFIX_TOKEN` secret.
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
`repoutils autofix <PR>` starts a fix run as the comment does, for a client that can't post the comment as it is (such as Claude Code on the web).
It finds the push run by `fix-push.yml`'s run name, which names the fix run.
Each `/autofix` reports its outcome (success or failure) in a new PR comment, which notifies the PR's subscribers as an edit wouldn't, and hides the earlier reports as outdated.
GitHub won't start the branch's `fix.yml` while the branch's `actions.lock` doesn't list every action it uses.
When that happens, `autofix-comment.yml`'s `relock` job (repoutils' `autofix-relock` action) relocks the branch with no write-capable token and runs nothing from the branch.
Its `retry` job then has `fix-push.yml` push that relock (a single commit that changes only `actions.lock`) and starts PR Fixes again on the new head.
The fix runs on the branch rather than on `master` because code in a run can write to the Actions cache of the run's branch.
If it ran on `master`, the branch's code could plant cache entries that `master`'s jobs would restore.
`AUTOFIX_TOKEN` is a fine-grained token with only contents and workflows write on this repository, so its push triggers CI (unlike a `GITHUB_TOKEN` push).
It needs workflows write to push `.github/workflows/actions.lock`, which `just fix` regenerates.
`fix-push.yml` checks that the bundle holds at most a clean merge of the base branch and one commit of fixes that changes nothing under `.github/workflows` except `actions.lock`.
`AUTOFIX_TOKEN` lives in the `autofix` environment, which only `master` can deploy to, as with `release`.
A branch that predates `fix.yml` has to merge `master` in before `/autofix` can run on it.

## Releases and GitHub settings

Releases are cut from `master`.
The Bump Version workflow (run from `master`) opens a PR bumping `version` in `pyproject.toml` and `uv.lock` with the `GH_ACTIONS_TOKEN` secret.
It uses repoutils' `bump-version` action, which edits both files as text and runs no uv alongside the token.
Once the PR merges, `ci.yml`'s `release` job uses repoutils' `release-tag` action to push the tag `v<version>` over SSH with the `RELEASE_DEPLOY_KEY` deploy key.
That tag triggers `publish-pypi.yml`, and the job then creates the GitHub release with its own `GITHUB_TOKEN`.
`publish-pypi.yml` publishes to TestPyPI and checks that the release installs from there.
It publishes the same files to PyPI only once Simon approves the `pypi` environment's deployment, which only `v*` tags can make.
`src/exolot/upstream.toml` holds the sonarlint-vscode release exolot downloads by default, and the digests it checks each VSIX against.
`repoutils github-releases bump` writes that file (configured in `pyproject.toml`'s `[tool.repoutils.github-releases.sonarlint-vscode]`), so don't edit it by hand.
The Bump GitHub releases workflow (`bump-github-releases.yml`) runs it daily on `master` and opens a PR with `GH_ACTIONS_TOKEN` when sonarlint-vscode has a newer release at least 7 days old.
It takes the digests from GitHub's releases API without downloading anything, so check that PR's `integration` job (which isn't required) before merging it, and cut a release after.
`just github-releases-check` reports whether there's a newer release.
It isn't part of `just check`, as a new release would then fail unrelated PRs.
`GH_ACTIONS_TOKEN` and `RELEASE_DEPLOY_KEY` live in the `release` environment, which only `master` can deploy to, so a workflow run from any other branch can't read them.
`bump-uv.yml` splits its work across two jobs so no job runs the new uv alongside a write-capable token.
Its `bump` job re-locks `uv.lock` with a read-only `GITHUB_TOKEN` and `enable-cache: false`, and its `push` job runs no uv and opens the PR with `UV_BUMP_TOKEN`.
`UV_BUMP_TOKEN` is a fine-grained token on this repository with contents, pull requests and workflows write.
It lives in the `uv-bump` environment, which only `master` can deploy to, kept apart from `release` and `autofix` so each job gets only the token it needs.
The Dependabot merge workflow (`dependabot-merge.yml`, run by hand from `master`) runs `repoutils dependabot-merge` through repoutils' `dependabot-merge` action.
It syncs the open Dependabot PRs with `master` and squash-merges them one at a time, skipping any with a conflict, an unresolved review thread or a failed check.
It stops if a check on `master`'s latest commit fails, and its `dry-run` input merges nothing.
It uses `DEPENDABOT_MERGE_TOKEN`, a fine-grained token on this repository with contents, pull requests, workflows and actions write.
That token lives in the `dependabot-merge` environment, which only `master` can deploy to, kept apart from the others as it can merge into `master`.
It isn't the `GITHUB_TOKEN`, which can't get workflows write.
A merge made with the `GITHUB_TOKEN` would also start no CI (nor a release) on `master`.
The Inspect Secrets workflow (`inspect-secrets.yml`, run by hand from `master`) runs `repoutils secrets inspect` on each secret `[tool.repoutils.secrets]` lists.
It reports each GitHub token's type, owner and expiry (never its value) in its job summary, and fails when a token expires within 14 days or GitHub rejects it.
Each job runs repoutils' `inspect-secrets` action, which uploads the job's step summary as `step-summaries-<job>-<environment>`.
Its `plan` job lists the environments with `repoutils secrets environments`, so its matrix has one job for the repository and one per environment that holds secrets, as a job gets an environment's secrets only by deploying to it.
`just inspect-secrets` starts that workflow from your machine and prints its summaries (it needs a token with Actions write access, e.g. `gh auth login`'s).
`just inspect-secrets --run-id <run>` prints an earlier run's summaries instead.
The Export Secrets workflow (`export-secrets.yml`, run from `master`) backs up the values of the same secrets with `repoutils secrets export`.
It encrypts them with age to the GitHub SSH key that the `SECRETS_EXPORT_KEY` Actions variable names, as `USER/SHA256:<fingerprint>`.
Each job uploads its encrypted file as an artifact kept for a day.
Its `plan` job lists the environments with `repoutils secrets environments`, so its matrix has one job for the repository and one per environment, with no job to add for a new one.
`DEPENDABOT_FIX_TOKEN` can't be exported, as only Dependabot's runs get Dependabot secrets.
`just export-secrets` starts that workflow from your machine, decrypts the export with your SSH key, prints it as TOML and deletes the artifacts.
That is how to copy secrets between environments or repositories.
CodeQL flags the workflow's `toJSON(secrets)`, as it does Inspect Secrets', which is by design.
`ci.yml`'s `secrets-export` job checks on every push and PR that the export still works, by round-tripping made-up secrets (never real ones) with `repoutils secrets export --self-test`.
Two tag rulesets protect `v*` tags: nobody can move or delete one, and only a deploy key can create one.
That deploy key must be the repository's only one with write access, as the ruleset's bypass covers them all.
Immutable releases stop a published release's assets and tag from changing.
A poisoned Actions cache entry can't reach the jobs that publish, attest, tag or bump a release.
Those that build, publish or attest install uv with `enable-cache: false` (`build-dist` and `prepare-publish` do), and those that tag or bump install no uv at all.

`pyproject.toml`'s `[tool.repoutils]` declares these settings along with the labels, the repository settings and `master`'s ruleset.
`just github-settings-check` checks that the repository matches it, and `just github-settings-ensure` applies it (see repoutils' README).
Both need a token with administration access, which neither CI nor Claude Code sessions have, so Simon runs them.
When you change a setting on GitHub, change `pyproject.toml` to match, and the other way round.

## exolot's findings on itself

CI's `self-analysis` job runs exolot on its own code with the `analyze` action from the workflow's own commit (`uses: $/.github/actions/analyze`), which also tests the action downstream projects use.
The action runs exolot from source with the runner's `python3` (`--exit-zero --diff-base origin/<base branch>` on PRs), so keep exolot free of runtime dependencies.
You can run it yourself with `just self-analyze --exit-zero`, adding `--diff-base origin/master --changed-only` to see just the findings on lines you changed (it downloads the language server like `just integration`).
It shows the findings as annotations on the PR's diff (`--annotations`) and lists them in its job summary.
On non-Dependabot PRs from this repository, it also posts them as a PR comment with the findings on changed lines first.
The report is made with `--format github-comment`, which starts with the policy in `pyproject.toml`'s `[tool.exolot]` `preamble`.
The `post-self-analysis` job posts it with `repoutils post-comment --hide-previous`, hiding the previous run's comment as outdated.
The findings are for information only, and `--exit-zero` means findings never fail the job (though a failed analysis still does).

- Judge each finding on one question: would the change it asks for make the code better (a real bug fixed, or code that's clearer, simpler or safer)?
  If so, make it, and if not, leave it.
  For metric rules such as cognitive complexity (`python:S3776`), sketch the actual refactor and judge the result.
  How far the code is over the threshold is not a reason to fix or to ignore it.
  A refactor that only moves complexity into helpers that don't name a real idea, or splits code that reads best as one piece, makes the code worse, so leave that finding.
- Pay most attention to findings on lines your PR changes.
  Don't widen a PR to fix findings elsewhere unless asked.
- A finding you've chosen to ignore doesn't block a PR and needs no reply or explanation.
- Don't suppress an ignored finding: no `NOSONAR` or `noqa` comments, and no `--rules` file to turn rules off.
  The comment's list of findings is fine as it is.

## Test warnings policy

pytest turns every warning into an error (`filterwarnings = ["error"]` in `pyproject.toml`).
This matters most for `ResourceWarning` because exolot spawns the language server and talks to it over pipes.
A process or pipe that isn't closed shows up as a `ResourceWarning`, often in a later test than the one that leaked it.
Fix the cause of a warning rather than filtering it.
If one really can't be fixed (e.g. it comes from a dependency), filter only that warning by category and message as narrowly as possible, with a comment saying why.
Use one test's `@pytest.mark.filterwarnings` rather than `pyproject.toml` if only one test triggers it.
Never add a blanket ignore such as `ignore::ResourceWarning` or `ignore::DeprecationWarning`.

## Issue labels

Issues are labelled `dimension:value`.
When you file an issue, give it one `type:` and one `priority:` label, a `size:` label unless it's a parent issue, and any `concern:` labels that apply.

- `type:` (exactly one): `bug` (something behaves wrongly), `feature` (a new capability), `improvement` (makes something that already works better), `maintenance` (refactors, dead code, CI, dependencies, with no visible change) or `docs` (documentation only).
- `priority:` (exactly one, defined by what to do about it): `p0` (drop everything when a release is broken, e.g. `uvx exolot` fails or reports wrong results), `p1` (do next), `p2` (worth doing when convenient) or `p3` (someday/maybe).
- `size:` (exactly one, except on parent issues), by how many PRs it takes rather than hours: `s` (one small PR), `m` (one PR that needs some design) or `l` (several PRs).
  An `l` issue should become a parent issue with sub-issues.
  Parent issues get no `size:` label, and their sub-issues do.
- `concern:` (zero or more):
  - `security`: a security risk or hardening, e.g. verifying the VSIX or JRE download.
  - `upstream`: depends on how SonarSource's VSIX or language server behaves, so a new VSIX release can break or change it.
  - `platform`: specific to an OS or architecture, e.g. linux-arm64, which has no platform VSIX.
  - `breaking`: changes CLI flags, output or exit codes that users' scripts rely on.

  These are separate from `type:`, as a security problem can be a bug, a missing feature or a maintenance job.

`question` is for issues that ask something rather than report or request something.
`dependencies` marks Dependabot's PRs, which also get `type:maintenance` (`.github/dependabot.yml` sets both).
Close duplicates and things that won't be done with GitHub's "duplicate" and "not planned" close reasons (there are no labels for them).

An open issue with no `priority:` label is untriaged (`is:open -label:priority:p0 -label:priority:p1 -label:priority:p2 -label:priority:p3`).
When asked what to work on next, start from the `priority:p1` issues.
Update an issue's labels when you learn more about it, e.g. when its fix turns out bigger than its `size:`, or when it's split into sub-issues and so loses its `size:`.
Use only these labels: applying a label that doesn't exist creates a new grey one, so a typo or a new value silently adds to the scheme.
Propose a new dimension or value to the owner rather than inventing one.
