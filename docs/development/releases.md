# Releases and GitHub settings

## Releases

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
It takes the digests from GitHub's releases API without downloading anything.
So check that PR's `integration` job (which isn't required) before merging it, and cut a release after.
`just github-releases-check` reports whether there's a newer release.
It isn't part of `just check`, as a new release would then fail unrelated PRs.
`GH_ACTIONS_TOKEN` and `RELEASE_DEPLOY_KEY` live in the `release` environment, which only `master` can deploy to, so a workflow run from any other branch can't read them.

## Downstream projects

skissane/netrecon and skissane/taxtracker use exolot, and pin it twice: in `uv.lock` and in the `uses:` of its `analyze` action in their CI.
The `DOWNSTREAM_REPOS` Actions variable names them, as space-separated `owner/name`.
The Bump downstream workflow (`bump-downstream.yml`) moves both pins together, as `check-pins` there needs the action's ref to be the commit that `uv.lock`'s exolot was built from.
It runs when Publish succeeds on a `v*` tag, and opens one PR in each downstream.
The PR moves the pin, re-locks, moves the `uses:` to the new tag and regenerates `actions.lock`.
It leaves each PR open for review once its checks pass, re-running failed jobs once (PyPI can be slow to list a release).
A Publish run started by hand on `master` publishes a dev version to TestPyPI.
Bump downstream then makes a test run, opening draft TEST PRs that it closes once their checks pass.
A run of Publish on another branch, such as one started by `/testpypi`, makes no test run.
Run Bump downstream by hand from `master` with a version, and for a dev version the commit it was built from, to bump again.
A release's bump PR closes the downstream's open `upgrade:exolot` issues when it merges.
A TEST PR closes none, as it never merges.
Before a release that needs changes downstream, run the Upgrade issues workflow (`upgrade-issues.yml`) by hand from `master`.
It creates that label and an issue in each downstream where they are missing.
Then describe the changes each downstream needs in its issue.
With its `list` input, it only lists the open upgrade issues, in its step summary and the `step-summaries-upgrade-issues` artifact.
Both workflows use repoutils' `downstream-*` actions, which run repoutils from their own commit, and follow repoutils' [Bumping downstream projects](https://github.com/sjktools/repoutils/blob/main/docs/downstream.md) guide.
They write with `DOWNSTREAM_TOKEN`, which lives in the `downstream` environment that only `master` can deploy to.
It's one fine-grained token with Contents, Pull requests, Issues, Actions and Workflows `write` on both downstreams.

## Secrets

The Inspect Secrets workflow (`inspect-secrets.yml`, run by hand from `master`) runs `repoutils secrets inspect` on each secret `[tool.repoutils.secrets]` lists.
It reports each GitHub token's type, owner and expiry (never its value) in its job summary, and fails when a token expires within 14 days or GitHub rejects it.
Each job runs repoutils' `inspect-secrets` action, which uploads the job's step summary as `step-summaries-<job>-<environment>`.
Its `plan` job lists the environments with `repoutils secrets environments`.
So its matrix has one job for the repository and one per environment that holds secrets, as a job gets an environment's secrets only by deploying to it.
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

## GitHub settings

`pyproject.toml`'s `[tool.repoutils]` declares these settings along with the labels, the repository settings, the Actions settings and `master`'s ruleset.
`just github-settings-check` checks that the repository matches it, and `just github-settings-ensure` applies it (see repoutils' README).
Both need a token with administration access, which neither CI nor Claude Code sessions have, so Simon runs them.
When you change a setting on GitHub, change `pyproject.toml` to match, and the other way round.
