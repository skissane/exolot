# AGENTS.md

Notes for AI coding agents (and humans) working on exolot.
See `README.md` for what exolot does, how it works and how to run the tests.

This file, `README.md` and the files in `docs/` are written one sentence per line rather than wrapped at a fixed width.
`just sentence-per-line-check` (part of `just check`) enforces that formatting.
`README.md` names no minimum versions of development tools such as uv and just, as each bump would leave them stale.

## Topic documents

Read the document for a topic before you change what it describes.

- [Checks](docs/development/checks.md) describes the recipes that `just check` runs, other than ruff, mypy and pyright (see [Commands](#commands)) and the pin, lock and secrets checks (in CI and workflows).
  Read it when a check fails, or before you add or change one.
- [CI and workflows](docs/development/ci.md) describes `ci.yml`, the tool pins, `actions.lock`, repoutils' composite actions, the coverage and report jobs, and step summaries.
  Read it before you change a workflow or a composite action in `.github/`.
- [Dependency updates](docs/development/dependencies.md) describes the Dependabot jobs, Bump uv and `dependabot-merge.yml`.
  Read it before you change how dependencies are bumped, or when a Dependabot or Bump uv PR fails.
- [Comment commands](docs/development/comment-commands.md) describes `/autofix` and the workflows behind it.
  Read it before you use `/autofix` or change its workflows.
- [Releases and GitHub settings](docs/development/releases.md) describes how a release is tagged and published, the downstream bump PRs, the upstream VSIX pins, the secrets and their environments, and the repository's settings.
  Read it before you cut a release, change the downstream workflows, or change a secret, an environment or a setting on GitHub.

Codex loads at most 32 KiB of instructions, so `just check-agents-md` (part of `just check`) fails if this file is larger.
Keep it under 16 KiB, to leave room for growth, and put detail that only some changes need in a topic document, linked from the list above with a note on when to read it.

## Commands

CI (`.github/workflows/ci.yml`) calls the `justfile`'s recipes rather than running commands inline.
Run `just ci` before opening a PR to run everything CI runs.
`just check` runs every check without fixing anything or running tests.
`just fix` applies every autofix, and `just --list` shows the individual recipes.
`just check` and `just fix` both need `gh` logged in with the gh-actions-lock extension for `actions-lock-check` and `actions-lock` (see [CI and workflows](docs/development/ci.md#actionslock)).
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
Before opening a PR, also run `just patch-coverage`.
It runs `just coverage` (tests with a coverage report and `coverage.xml`) and reports which changed lines since `origin/master` the tests miss.
Pass another base as its first argument when needed, e.g. `just patch-coverage origin/some-branch`.
Cover the changed lines it reports where a test is worth it.
`just ci` leaves out CI's `integration` job (`just integration`), which runs the end-to-end tests and downloads the ~250 MB language server.
Run `just integration` yourself when you change how exolot talks to the server or unpacks it.
After changing any `uses:`, run `just actions-lock` (part of `just fix`), which runs `repoutils actions-lock` to update `.github/workflows/actions.lock`.
`gh actions-lock` needs GitHub's GraphQL API, which Claude Code sessions can't reach.
In those sessions `just check` fails at `actions-lock-check` and `just fix` fails at its last step, `actions-lock` (after its other fixes have run).
Run the other recipes `check` lists instead.
In those sessions, after a `uses:` change, open the PR as a draft and comment `/autofix` (see [Comment commands](docs/development/comment-commands.md)) to relock in Actions and push the result.
When you add a step to CI, add it as a recipe and include it in `check`, `fix` or `ci` as fits so `just ci` keeps matching CI.

## Long files and added suppressions

Two more reports are for information only.
What they find never fails anything, though an error running one (a bad setting, a failed git command or a failed GitHub request) still does.
`just long-files` lists the Python files over `[tool.repoutils.long-files]`' limit of 500 lines, with the ones changed since `origin/master` first.
Split a long file only where that makes the code better, as the report's policy says.
A long file that is one cohesive unit can stay as it is.
`just added-strings` lists the `NOSONAR`, `# noqa`, `# type: ignore`, `# pragma: no cover`, `# pragma: no branch` and `# mypy:` comments and `if TYPE_CHECKING:` blocks added since `origin/master` (`[tool.repoutils.added-strings]` configures them), making the rule against suppressing findings in the next section easy to check.
Its regexes match only a real comment or `if` line rather than a string or test data naming one, and `tests/test_added_strings.py` checks them.
Keep each added one that's actually needed, with no reply or explanation, and remove the rest.
CI runs both and posts their reports (see [CI and workflows](docs/development/ci.md#long-files-and-added-strings)).

## exolot's findings on itself

CI's `self-analysis` job runs exolot on its own code with the `analyze` action from the workflow's own commit (`uses: $/.github/actions/analyze`), which also tests the action downstream projects use.
The action runs exolot from source with the runner's `python3` (`--exit-zero --diff-base origin/<base branch>` on PRs), so keep exolot free of runtime dependencies.
You can run it yourself with `just self-analyze --exit-zero`, adding `--diff-base origin/master --changed-only` to see just the findings on lines you changed (it downloads the language server like `just integration`).
It shows the findings as annotations on the PR's diff (`--annotations`) and lists them in its job summary.
On non-Dependabot PRs from this repository, it also posts them as a PR comment with the findings on changed lines first.
The report is made with `--format github-comment`, which starts with the policy in `pyproject.toml`'s `[tool.exolot]` `preamble`.
The `post-self-analysis` job posts it with the `post` action from the workflow's own commit (which wraps repoutils' `post-comment`), hiding the previous run's comment as outdated.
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
`upgrade:repoutils` marks issues listing changes that the next repoutils upgrade needs, which repoutils' bump PRs close.
Close duplicates and things that won't be done with GitHub's "duplicate" and "not planned" close reasons (there are no labels for them).

An open issue with no `priority:` label is untriaged (`is:open -label:priority:p0 -label:priority:p1 -label:priority:p2 -label:priority:p3`).
When asked what to work on next, start from the `priority:p1` issues.
Update an issue's labels when you learn more about it, e.g. when its fix turns out bigger than its `size:`, or when it's split into sub-issues and so loses its `size:`.
Use only these labels: applying a label that doesn't exist creates a new grey one, so a typo or a new value silently adds to the scheme.
Propose a new dimension or value to the owner rather than inventing one.
