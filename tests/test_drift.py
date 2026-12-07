"""Tests for context drift detection."""

from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

import pytest

from contextly.drift import check_context_file, find_context_files, parse_entry_points


def git(root: Path, *args: str, date: str | None = None) -> None:
    env = os.environ.copy()
    if date:
        env["GIT_AUTHOR_DATE"] = date
        env["GIT_COMMITTER_DATE"] = date

    subprocess.run(
        ["git", *args],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A git repo with one committed source file."""
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "test@example.com")
    git(tmp_path, "config", "user.name", "Test")
    (tmp_path / "app.py").write_text("print('hi')\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "init", date="2026-01-01T00:00:00")
    return tmp_path


def test_parse_entry_points() -> None:
    document = (
        "# Project\n\n"
        "## Key Entry Points\n"
        "- `app.py`\n"
        "- `pkg/main.py`\n\n"
        "## Next Section\n"
        "- `ignored.py`\n"
    )

    assert parse_entry_points(document) == ["app.py", "pkg/main.py"]


def test_parse_entry_points_empty() -> None:
    assert parse_entry_points("# Project\n\n## Tech Stack\n") == []


def test_parse_entry_points_without_key_prefix() -> None:
    document = "## Entry Points\n- `app.py`\n\n## Conventions\n"

    assert parse_entry_points(document) == ["app.py"]


def test_find_context_files(tmp_path: Path) -> None:
    (tmp_path / "CLAUDE.md").write_text("# Test")
    (tmp_path / ".cursorrules").write_text("rules")

    found = {path.name for path in find_context_files(tmp_path)}

    assert found == {"CLAUDE.md", ".cursorrules"}


def test_fresh_context_has_no_issues(repo: Path) -> None:
    context = repo / "CLAUDE.md"
    context.write_text("## Key Entry Points\n- `app.py`\n")

    assert check_context_file(repo, context) == []


def test_missing_entry_point_is_reported(repo: Path) -> None:
    context = repo / "CLAUDE.md"
    context.write_text("## Key Entry Points\n- `deleted.py`\n")

    issues = check_context_file(repo, context)

    assert [issue.kind for issue in issues] == ["missing-entry-point"]
    assert "deleted.py" in issues[0].detail


def test_stale_against_git_history(repo: Path) -> None:
    context = repo / "CLAUDE.md"
    context.write_text("## Key Entry Points\n- `app.py`\n")

    old = 1_600_000_000
    os.utime(context, (old, old))

    issues = check_context_file(repo, context)

    assert any(issue.kind == "stale" for issue in issues)


def test_committed_context_goes_stale_after_source_commit(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "test@example.com")
    git(tmp_path, "config", "user.name", "Test")
    (tmp_path / "app.py").write_text("print('hi')\n")
    (tmp_path / "CLAUDE.md").write_text("## Key Entry Points\n- `app.py`\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "init", date="2026-01-01T00:00:00")

    (tmp_path / "app.py").write_text("print('bye')\n")
    git(tmp_path, "add", "app.py")
    git(tmp_path, "commit", "-q", "-m", "change", date="2026-01-02T00:00:00")

    issues = check_context_file(tmp_path, tmp_path / "CLAUDE.md")

    assert any(
        issue.kind == "stale" and "predates" in issue.detail
        for issue in issues
    )


def test_modified_context_uses_mtime(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "test@example.com")
    git(tmp_path, "config", "user.name", "Test")
    (tmp_path / "app.py").write_text("print('hi')\n")
    (tmp_path / "CLAUDE.md").write_text("## Key Entry Points\n- `app.py`\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "init", date="2026-01-01T00:00:00")

    (tmp_path / "app.py").write_text("print('bye')\n")
    git(tmp_path, "add", "app.py")
    git(tmp_path, "commit", "-q", "-m", "change", date="2026-01-02T00:00:00")

    (tmp_path / "CLAUDE.md").write_text(
        "## Key Entry Points\n- `app.py`\n\nRegenerated locally.\n"
    )

    issues = check_context_file(tmp_path, tmp_path / "CLAUDE.md")

    assert not any(issue.kind == "stale" for issue in issues)


def test_age_fallback_without_git(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("print('hi')\n")
    context = tmp_path / "CLAUDE.md"
    context.write_text("## Key Entry Points\n- `app.py`\n")

    old = time.time() - 8 * 86400
    os.utime(context, (old, old))

    issues = check_context_file(tmp_path, context)

    assert any(issue.kind == "stale" for issue in issues)
