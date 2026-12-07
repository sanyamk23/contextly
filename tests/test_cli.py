"""Tests for the CLI."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest
from click.testing import CliRunner

from contextly.cli import main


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
def git_repo(tmp_path: Path) -> Path:
    """A git repo with one committed source file."""
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "test@example.com")
    git(tmp_path, "config", "user.name", "Test")
    (tmp_path / "app.py").write_text("print('hi')\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "init", date="2026-01-01T00:00:00")
    return tmp_path


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


@pytest.fixture
def sample_project(tmp_path: Path) -> Path:
    """Create a realistic sample project."""
    # Main app
    (tmp_path / "app.py").write_text('''"""Main application module."""
import os
from flask import Flask

app = Flask(__name__)

@app.route("/")
def index():
    return "Hello"

if __name__ == "__main__":
    app.run()
''')

    # Utils
    (tmp_path / "utils.py").write_text('''"""Utility functions."""
def format_name(first: str, last: str) -> str:
    return f"{first} {last}"
''')

    # Tests
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_app.py").write_text('''"""Tests for app."""
import pytest
from app import app

def test_index():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
''')

    # Config
    (tmp_path / "requirements.txt").write_text("flask>=2.0\npytest>=7.0\n")
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "sample-app"\ndescription = "A sample Flask app"\n')

    return tmp_path


def test_cli_version(runner: CliRunner) -> None:
    result = runner.invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "contextly" in result.output


def test_cli_generate_claude(runner: CliRunner, sample_project: Path) -> None:
    result = runner.invoke(main, ["generate", "-d", str(sample_project), "-o", str(sample_project / "CLAUDE.md")])
    assert result.exit_code == 0
    assert (sample_project / "CLAUDE.md").exists()
    content = (sample_project / "CLAUDE.md").read_text()
    assert len(content) > 50


def test_cli_generate_writes_into_target_directory(runner: CliRunner, sample_project: Path) -> None:
    result = runner.invoke(main, ["generate", "-d", str(sample_project)])
    assert result.exit_code == 0
    assert (sample_project / "CLAUDE.md").exists()


def test_cli_generate_reports_custom_output_name(runner: CliRunner, sample_project: Path) -> None:
    output = sample_project / "custom.md"
    result = runner.invoke(
        main,
        ["generate", "-d", str(sample_project), "-o", str(output)],
    )
    assert result.exit_code == 0
    assert "custom.md" in result.output


def test_cli_generate_cursor(runner: CliRunner, sample_project: Path) -> None:
    result = runner.invoke(main, ["generate", "-f", "cursor", "-d", str(sample_project), "-o", str(sample_project / ".cursorrules")])
    assert result.exit_code == 0
    assert (sample_project / ".cursorrules").exists()


def test_cli_generate_generic(runner: CliRunner, sample_project: Path) -> None:
    result = runner.invoke(main, ["generate", "-f", "generic", "-d", str(sample_project), "-o", str(sample_project / "CONTEXT.md")])
    assert result.exit_code == 0
    assert (sample_project / "CONTEXT.md").exists()


def test_cli_analyze(runner: CliRunner, sample_project: Path) -> None:
    result = runner.invoke(main, ["analyze", "-d", str(sample_project)])
    assert result.exit_code == 0
    assert "flask" in result.output.lower() or "Flask" in result.output


def test_cli_analyze_json(runner: CliRunner, sample_project: Path) -> None:
    result = runner.invoke(main, ["analyze", "-d", str(sample_project), "--json"])
    assert result.exit_code == 0
    import json
    data = json.loads(result.output)
    assert "total_files" in data
    assert data["total_files"] > 0


def test_cli_cost(runner: CliRunner, sample_project: Path) -> None:
    result = runner.invoke(main, ["cost", "-d", str(sample_project)])
    assert result.exit_code == 0
    assert "savings" in result.output.lower() or "cost" in result.output.lower()


def test_cli_check(runner: CliRunner, sample_project: Path) -> None:
    result = runner.invoke(main, ["check", "-d", str(sample_project)])
    # check should not fail, even if no context file exists
    assert result.exit_code == 0


def test_cli_check_with_context_file(runner: CliRunner, sample_project: Path) -> None:
    (sample_project / "CLAUDE.md").write_text("# Test")
    result = runner.invoke(main, ["check", "-d", str(sample_project)])
    assert result.exit_code == 0
    assert "Found" in result.output


def test_cli_check_strict_fails_without_context(runner: CliRunner, sample_project: Path) -> None:
    result = runner.invoke(main, ["check", "--strict", "-d", str(sample_project)])
    assert result.exit_code == 1
    assert "No context file found" in result.output


def test_cli_check_strict_fails_on_broken_entry_point(runner: CliRunner, sample_project: Path) -> None:
    (sample_project / "CLAUDE.md").write_text("## Key Entry Points\n- `missing.py`\n")
    result = runner.invoke(main, ["check", "--strict", "-d", str(sample_project)])
    assert result.exit_code == 1
    assert "missing-entry-point" in result.output


def test_cli_check_strict_passes_when_regeneration_matches(
    runner: CliRunner,
    git_repo: Path,
) -> None:
    """A commit that does not change the generated output is not drift."""
    assert runner.invoke(main, ["generate", "-d", str(git_repo)]).exit_code == 0
    git(git_repo, "add", ".")
    git(git_repo, "commit", "-q", "-m", "context", date="2026-01-02T00:00:00")

    (git_repo / "app.py").write_text("print('hello')\n")
    git(git_repo, "add", ".")
    git(git_repo, "commit", "-q", "-m", "message only", date="2026-01-03T00:00:00")

    result = runner.invoke(main, ["check", "--strict", "-d", str(git_repo)])

    assert result.exit_code == 0
    assert "Fresh" in result.output


def test_cli_check_strict_reports_content_drift(
    runner: CliRunner,
    git_repo: Path,
) -> None:
    """A source change that alters the generated output fails the check."""
    assert runner.invoke(main, ["generate", "-d", str(git_repo)]).exit_code == 0
    git(git_repo, "add", ".")
    git(git_repo, "commit", "-q", "-m", "context", date="2026-01-02T00:00:00")

    (git_repo / "extra.py").write_text("def helper():\n    return 1\n")
    git(git_repo, "add", ".")
    git(git_repo, "commit", "-q", "-m", "add module", date="2026-01-03T00:00:00")

    result = runner.invoke(main, ["check", "--strict", "-d", str(git_repo)])

    assert result.exit_code == 1
    assert "differs from a fresh generation" in result.output
