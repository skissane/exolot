"""The commit a build of exolot comes from.

repoutils' ``repoutils-build-info`` hatchling hook (enabled in
``pyproject.toml``) writes ``build_info.json`` into the sdist and the wheel,
such as ``{"commit": "<sha>", "dirty": false, "tag": "v1.0", "distance": 3}``.
exolot reads the file itself rather than importing repoutils, which is a build
requirement, not a runtime dependency. A source checkout and an editable install have no file, and so no
commit.
"""

import json
from dataclasses import dataclass
from importlib.resources import files

from .jsontypes import is_json_object

FILE = "build_info.json"


@dataclass(frozen=True)
class BuildInfo:
    # The full hash of the commit the build comes from, or None if unknown.
    commit: str | None
    # Whether a file differed from that commit, or None if unknown.
    dirty: bool | None
    # The nearest ``v`` tag the commit comes from, and how many commits it is
    # after it, or None if unknown (a shallow clone, or no such tag).
    tag: str | None = None
    distance: int | None = None


UNKNOWN = BuildInfo(None, None)


def read() -> BuildInfo:
    """The build's commit, or UNKNOWN if there's no file or it isn't valid."""
    try:
        data = json.loads(files("exolot").joinpath(FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return UNKNOWN
    if not is_json_object(data):
        return UNKNOWN
    commit = data.get("commit")
    dirty = data.get("dirty")
    tag = data.get("tag")
    distance = data.get("distance")
    known_tag = (
        isinstance(tag, str)
        and bool(tag)
        and isinstance(distance, int)
        and not isinstance(distance, bool)
        and distance >= 0
    )
    return BuildInfo(
        commit if isinstance(commit, str) and commit else None,
        dirty if isinstance(dirty, bool) else None,
        tag if known_tag else None,
        distance if known_tag else None,
    )


def describe(version: str, info: BuildInfo) -> str:
    """One line, as ``exolot --version`` prints it, such as
    ``exolot 0.5.0 (0123456789ab)``, or ``exolot 0.5.0 (0123456789ab, 3
    commits after v0.5.0)`` for a build from a commit after its tag. It matches
    ``repoutils --version``, which ``repoutils check-install --version-line``
    (``just smoke`` and ``just check-release``) checks."""
    line = f"exolot {version}"
    if info.commit is not None:
        line += f" ({info.commit[:12]}{' with uncommitted changes' if info.dirty else ''}"
        if info.tag is not None and info.distance:
            line += f", {info.distance} commit{'s' if info.distance != 1 else ''} after {info.tag}"
        line += ")"
    return line
