import subprocess
import sys
from pathlib import Path
from typing import NoReturn

import pytest

from exolot.gitdiff import Changes, GitError, changes_since, parse_diff
from tests.conftest import git

DIFF = """\
diff --git a/src/a.py b/src/a.py
--- a/src/a.py
+++ b/src/a.py
@@ -3,2 +3,2 @@ def f():
-    x = 1
--- not a header
+    x = 2
++++ b/not a header
@@ -10,2 +10,0 @@ def g():
-    a = 1
-    b = 2
@@ -20,0 +21 @@
+z = 4
diff --git a/old.py b/old.py
--- a/old.py
+++ /dev/null
@@ -1 +0,0 @@
-gone
diff --git a/has space.py b/has space.py
--- a/has space.py\t
+++ b/has space.py\t
@@ -1 +1 @@
-x
+y
diff --git a/new.py b/new.py
--- /dev/null
+++ b/new.py
@@ -0,0 +1,2 @@
+a
+b
"""


def test_parse_diff() -> None:
    assert parse_diff(DIFF) == {"src/a.py": {3, 4, 21}, "has space.py": {1}, "new.py": {1, 2}}


def test_changes_since_the_merge_base(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (repo / "a.py").write_text("one\nTWO\nthree\nfour\n")
    git(repo, "commit", "-q", "-am", "change a")
    # Changes on master since the branch point aren't the branch's.
    git(repo, "checkout", "-q", "master")
    (repo / "sub" / "b.py").write_text("B\n")
    git(repo, "commit", "-q", "-am", "change b")
    git(repo, "checkout", "-q", "topic")
    # Nor are ignored files, but uncommitted and untracked ones are.
    (repo / ".gitignore").write_text("ignored.py\n")
    (repo / "ignored.py").write_text("x\n")
    (repo / "sub" / "new.py").write_text("x\n")
    monkeypatch.chdir(repo / "sub")
    changes = changes_since("master")
    assert changes.lines == {repo / "a.py": {2, 4}}
    assert changes.new_files == {repo / ".gitignore", repo / "sub" / "new.py"}
    assert changes.files() == {repo / "a.py", repo / ".gitignore", repo / "sub" / "new.py"}
    assert changes.touches(repo / "a.py", 2)
    assert not changes.touches(repo / "a.py", 1)
    assert changes.touches(repo / "sub" / "new.py", 7)
    assert not changes.touches(repo / "sub" / "b.py", 1)


def test_changes_ignore_the_users_diff_prefix_settings(repo: Path) -> None:
    git(repo, "config", "diff.noprefix", "true")
    (repo / "a.py").write_text("ONE\ntwo\nthree\n")
    assert changes_since("master", repo).lines == {repo / "a.py": {1}}


def test_changes_ignore_the_users_context_and_textconv_settings(repo: Path) -> None:
    git(repo, "config", "diff.interHunkContext", "10")
    git(repo, "config", "diff.upper.textconv", "tr a-z A-Z <")
    (repo / ".gitattributes").write_text("*.py diff=upper\n")
    git(repo, "add", ".gitattributes")
    git(repo, "commit", "-q", "-m", "attributes")
    (repo / "a.py").write_text("ONE\ntwo\nthree!\n")
    assert changes_since("master", repo).lines[repo / "a.py"] == {1, 3}


@pytest.mark.skipif(sys.platform == "win32", reason="Windows file names can't have tabs or quotes")
def test_changes_to_files_git_quotes_the_names_of(repo: Path) -> None:
    name = 'tab\t"quote"\\ é.py'
    (repo / name).write_text("x\n")
    git(repo, "add", name)
    assert changes_since("master", repo).lines == {repo / name: {1}}


@pytest.mark.skipif(sys.platform == "win32", reason="Windows drops trailing spaces from file names")
def test_changes_in_a_repo_whose_path_ends_in_a_space(repo: Path) -> None:
    spaced = repo.rename(repo.with_name("repo "))
    (spaced / "a.py").write_text("ONE\ntwo\nthree\n")
    assert changes_since("master", spaced).lines == {spaced / "a.py": {1}}


def test_parse_diff_unquotes_paths() -> None:
    diff = '+++ "b/a\\tb\\001\\"\\\\\\q.py"\n@@ -0,0 +1 @@\n+x\n'
    assert parse_diff(diff) == {'a\tb\x01"\\q.py': {1}}


def test_changes_since_an_unknown_ref(repo: Path) -> None:
    with pytest.raises(GitError, match="can't find commit 'nope'"):
        changes_since("nope", repo)


def test_changes_without_a_merge_base(repo: Path) -> None:
    git(repo, "checkout", "-q", "--orphan", "other")
    git(repo, "commit", "-q", "-m", "unrelated")
    with pytest.raises(GitError, match="can't find the merge base of 'master' and HEAD"):
        changes_since("master", repo)


def test_changes_outside_a_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    with pytest.raises(GitError, match="not in a git repository: fatal"):
        changes_since("master", tmp_path)


def test_changes_without_git(monkeypatch: pytest.MonkeyPatch) -> None:
    def run(*args: object, **kwargs: object) -> NoReturn:
        raise FileNotFoundError("git")

    monkeypatch.setattr(subprocess, "run", run)
    with pytest.raises(GitError, match="needs git"):
        changes_since("master")


def test_git_failure_without_a_message(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(subprocess, "run", lambda cmd, **kwargs: subprocess.CompletedProcess(cmd, 1, "", ""))
    with pytest.raises(GitError, match=r"^not in a git repository$"):
        changes_since("master")


def test_empty_changes() -> None:
    assert Changes().files() == set()


def test_changes_touch_any_line_of_a_range() -> None:
    changes = Changes(lines={Path("/a.py"): {5}})
    assert changes.touches(Path("/a.py"), 3, 6)
    assert not changes.touches(Path("/a.py"), 3, 4)
    assert not changes.touches(Path("/a.py"), 6, 2)
    assert changes.touches(Path("/a.py"), 5)
