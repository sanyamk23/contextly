"""Tests for the Claude Code hook installer."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from contextly.cli import main
from contextly.hooks import HOOK_COMMAND, has_hook, load_settings, settings_path


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


def commands(settings: dict) -> list[str]:
    groups = settings.get("hooks", {}).get("SessionStart", [])
    return [
        handler["command"]
        for group in groups
        for handler in group.get("hooks", [])
        if "command" in handler
    ]


def test_install_creates_settings(runner: CliRunner, tmp_path: Path) -> None:
    result = runner.invoke(main, ["hook", "install", "-d", str(tmp_path)])

    assert result.exit_code == 0
    settings = load_settings(settings_path(tmp_path))
    assert has_hook(settings)
    assert commands(settings) == [HOOK_COMMAND]


def test_install_is_idempotent(runner: CliRunner, tmp_path: Path) -> None:
    runner.invoke(main, ["hook", "install", "-d", str(tmp_path)])
    result = runner.invoke(main, ["hook", "install", "-d", str(tmp_path)])

    assert result.exit_code == 0
    assert "Already installed" in result.output
    assert commands(load_settings(settings_path(tmp_path))).count(HOOK_COMMAND) == 1


def test_install_preserves_existing_settings(runner: CliRunner, tmp_path: Path) -> None:
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({
        "permissions": {"allow": ["Bash(pytest *)"]},
        "hooks": {
            "SessionStart": [
                {"hooks": [{"type": "command", "command": "echo other"}]},
            ],
        },
    }))

    result = runner.invoke(main, ["hook", "install", "-d", str(tmp_path)])

    assert result.exit_code == 0
    settings = load_settings(path)
    assert settings["permissions"] == {"allow": ["Bash(pytest *)"]}
    assert "echo other" in commands(settings)
    assert HOOK_COMMAND in commands(settings)


def test_install_rejects_invalid_settings(runner: CliRunner, tmp_path: Path) -> None:
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text("[]")

    result = runner.invoke(main, ["hook", "install", "-d", str(tmp_path)])

    assert result.exit_code == 1
    assert "Cannot update" in result.output


def test_install_reports_write_failure(runner: CliRunner, tmp_path: Path, monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("read-only file system")

    monkeypatch.setattr("contextly.cli.hooks_utils.write_settings", fail)

    result = runner.invoke(main, ["hook", "install", "-d", str(tmp_path)])

    assert result.exit_code == 1
    assert "Cannot update" in result.output


def test_install_tolerates_malformed_handler_list(runner: CliRunner, tmp_path: Path) -> None:
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"hooks": {"SessionStart": [{"hooks": 5}]}}))

    result = runner.invoke(main, ["hook", "install", "-d", str(tmp_path)])

    assert result.exit_code == 0
    assert has_hook(load_settings(path))


def test_uninstall_removes_only_our_hook(runner: CliRunner, tmp_path: Path) -> None:
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({
        "hooks": {
            "SessionStart": [
                {"hooks": [{"type": "command", "command": "echo other"}]},
            ],
        },
    }))

    runner.invoke(main, ["hook", "install", "-d", str(tmp_path)])
    result = runner.invoke(main, ["hook", "uninstall", "-d", str(tmp_path)])

    assert result.exit_code == 0
    settings = load_settings(path)
    assert not has_hook(settings)
    assert commands(settings) == ["echo other"]


def test_uninstall_without_hook(runner: CliRunner, tmp_path: Path) -> None:
    result = runner.invoke(main, ["hook", "uninstall", "-d", str(tmp_path)])

    assert result.exit_code == 0
    assert "Not installed" in result.output


def test_run_warns_when_no_context_file(runner: CliRunner, tmp_path: Path) -> None:
    result = runner.invoke(main, ["hook", "run", "-d", str(tmp_path)])

    assert result.exit_code == 0
    assert "no context file found" in result.output


def test_run_is_silent_when_fresh(runner: CliRunner, tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("print('hi')\n")
    (tmp_path / "CLAUDE.md").write_text("## Key Entry Points\n- `app.py`\n")

    result = runner.invoke(main, ["hook", "run", "-d", str(tmp_path)])

    assert result.exit_code == 0
    assert result.output == ""


def test_run_reports_broken_entry_point(runner: CliRunner, tmp_path: Path) -> None:
    (tmp_path / "CLAUDE.md").write_text("## Key Entry Points\n- `gone.py`\n")

    result = runner.invoke(main, ["hook", "run", "-d", str(tmp_path)])

    assert result.exit_code == 0
    assert "context drift detected" in result.output
    assert "gone.py" in result.output
