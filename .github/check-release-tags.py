#!/usr/bin/env python3
"""Check that every pinned service commit is a release (tsconfig#31, decision 1).

Servers write each station's configs for the versions of its services, so a
service may only be pinned at a commit that is a release: its tag equals
`version` in the service's pyproject.toml (optionally with a `v`) and points at
the pinned commit. Run in the image repository, after the submodules are
checked out:

    python3 .github/check-release-tags.py [submodule folder ...]
"""

import subprocess
import sys
import tomllib
from pathlib import Path

# The services whose config files servers write (tsconfig_schema.versions.SERVICES)
SERVICES = ("tsconfig", "tsschedule", "soundscapepipe", "yolobat", "pybirdedge", "pyradiotracking", "pylotekfsk")
FOLDERS = ("usr/local/src",)


def git(path: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True, check=True).stdout


def check(path: Path) -> str | None:
    """None if `path` is checked out at a release, else what is wrong."""
    version = tomllib.loads((path / "pyproject.toml").read_text())["project"]["version"]
    commit = git(path, "rev-parse", "HEAD").strip()
    tags = {}
    for line in git(path, "ls-remote", "--tags", "origin").splitlines():
        sha, ref = line.split("\t")
        name = ref.removeprefix("refs/tags/")
        if name.endswith("^{}"):
            tags[name[:-3]] = sha  # an annotated tag, peeled to its commit
        else:
            tags.setdefault(name, sha)
    for tag in (version, f"v{version}"):
        if tag in tags:
            return None if tags[tag] == commit else f"tag {tag} is {tags[tag][:7]}, not the pinned {commit[:7]}"
    return f"no tag {version} for the pinned {commit[:7]} (version in pyproject.toml)"


def main(folders: list[str]) -> int:
    problems = []
    for folder in folders or FOLDERS:
        for path in sorted(Path(folder).iterdir()):
            if path.name in SERVICES:
                problem = check(path)
                print(f"{path.name}: {problem or 'ok'}")
                if problem:
                    problems.append(path.name)
    if problems:
        print(f"Not a release: {', '.join(problems)}. Tag the service and pin the tag.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
