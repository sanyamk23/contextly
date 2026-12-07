"""Detect drift between a generated context file and the repository."""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from contextly.generator.context import OUTPUT_MAP
from contextly.utils.git import run_git

ENTRY_POINT_HEADERS = ("## Key Entry Points", "## Entry Points")

# Without git, fall back to a plain age check.
MAX_AGE_DAYS = 7

# Docs do not change the context, so a README-only commit should not mark it
# stale. The generated files are excluded for the same reason.
STALE_EXCLUDES = ("*.md", ".cursorrules")


@dataclass(frozen=True)
class DriftIssue:
    """One reason a context file no longer matches the repository."""

    kind: str
    detail: str

    def __str__(self) -> str:
        return self.detail


def find_context_files(root: Path) -> list[Path]:
    """Return every generated context file that exists under root."""
    return [
        root / filename
        for filename in OUTPUT_MAP.values()
        if (root / filename).is_file()
    ]


def parse_entry_points(document: str) -> list[str]:
    """Extract entry point paths from the Key Entry Points section."""
    entry_points: list[str] = []
    in_section = False

    for line in document.splitlines():
        stripped = line.strip()

        if stripped in ENTRY_POINT_HEADERS:
            in_section = True
            continue

        if in_section and stripped.startswith("## "):
            break

        if in_section and stripped.startswith("- `") and stripped.endswith("`"):
            entry_points.append(stripped[3:-1])

    return entry_points


def newest_source_commit(root: Path) -> Optional[int]:
    """Epoch seconds of the newest commit that changed a non-doc file."""
    args = ["log", "-1", "--format=%ct", "--", "."]
    args.extend(f":(exclude){pattern}" for pattern in STALE_EXCLUDES)

    output = run_git(args, cwd=root)
    if not output:
        return None

    try:
        return int(output)
    except ValueError:
        return None


def _relative_path(root: Path, path: Path) -> str:
    """Path relative to root, for git pathspecs."""
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.name


def is_modified(root: Path, path: Path) -> bool:
    """True when the context file differs from HEAD or is untracked."""
    output = run_git(
        ["status", "--porcelain", "--", _relative_path(root, path)],
        cwd=root,
    )
    return bool(output)


def context_timestamp(root: Path, path: Path) -> Optional[int]:
    """Epoch seconds to compare against the newest source commit.

    A CI checkout resets every file mtime to the checkout time, so mtime cannot
    detect a context file that was committed before later source changes. For a
    clean tracked file, use the commit that last changed it. For an untracked or
    locally modified file, use mtime because the working copy may already be
    regenerated.
    """
    if not is_modified(root, path):
        output = run_git(
            ["log", "-1", "--format=%ct", "--", _relative_path(root, path)],
            cwd=root,
        )
        if output:
            try:
                return int(output)
            except ValueError:
                pass

    try:
        return int(path.stat().st_mtime)
    except OSError:
        return None


def check_context_file(root: Path, path: Path) -> list[DriftIssue]:
    """Check one context file for staleness and broken entry points."""
    issues: list[DriftIssue] = []

    try:
        document = path.read_text(errors="ignore")
    except OSError as exc:
        return [DriftIssue("unreadable", f"cannot read {path.name}: {exc}")]

    missing = [
        entry_point
        for entry_point in parse_entry_points(document)
        if not (root / entry_point).exists()
    ]
    if missing:
        issues.append(DriftIssue(
            "missing-entry-point",
            f"{len(missing)} entry point(s) no longer exist: {', '.join(missing[:3])}",
        ))

    reference = context_timestamp(root, path)
    if reference is None:
        return issues

    commit_time = newest_source_commit(root)
    if commit_time is not None:
        if reference < commit_time:
            days = (commit_time - reference) / 86400
            issues.append(DriftIssue(
                "stale",
                f"{path.name} predates the newest source commit by {days:.1f} days",
            ))
    else:
        age_days = (time.time() - reference) / 86400
        if age_days > MAX_AGE_DAYS:
            issues.append(DriftIssue(
                "stale",
                f"{path.name} is {age_days:.0f} days old",
            ))

    return issues
