"""Fixtures for more than one test module."""

import json
import os
import subprocess
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def _outside_github_actions(monkeypatch: pytest.MonkeyPatch) -> None:
    """Run every test as if outside GitHub Actions, even in CI, so exolot
    doesn't link to the workflow's repository unless a test asks it to."""
    for name in ("GITHUB_ACTIONS", "GITHUB_SERVER_URL", "GITHUB_REPOSITORY", "GITHUB_RUN_ID"):
        monkeypatch.delenv(name, raising=False)


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repo whose master has a.py (three lines) and b.py, checked out on a
    branch "topic" from it, with the user's git config ignored."""
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for name in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{name}_NAME", "t")
        monkeypatch.setenv(f"GIT_{name}_EMAIL", "t@example.com")
    repo = tmp_path / "repo"
    (repo / "sub").mkdir(parents=True)
    git(repo, "init", "-q", "-b", "master")
    (repo / "a.py").write_text("one\ntwo\nthree\n")
    (repo / "sub" / "b.py").write_text("b\n")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "base")
    git(repo, "checkout", "-q", "-b", "topic")
    return repo.resolve()


# Flags for each kind of report, with the kind that `assert_empty_report` checks the output against.
EMPTY_REPORT_FLAGS: list[tuple[list[str], str]] = [
    (["--format", "json"], "json"),
    (["--format", "sarif"], "sarif"),
    (["--format", "markdown"], "markdown"),
    (["--format", "github-comment"], "github-comment"),
    (["--statistics", "--format", "json"], "json"),
    (["--statistics", "--format", "markdown"], "markdown"),
]


def assert_empty_report(out: str, report_kind: str) -> None:
    """Check that `out` is an empty report of `report_kind`: JSON's [], SARIF's run with no results, or
    Markdown's (and a GitHub comment's) "No issues found."."""
    if report_kind == "json":
        assert json.loads(out) == []
    elif report_kind == "sarif":
        log = json.loads(out)
        assert log["version"] == "2.1.0"
        assert len(log["runs"]) == 1
        assert log["runs"][0]["results"] == []
    else:
        assert "No issues found.\n" in out
