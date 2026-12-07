"""Install and remove the Claude Code SessionStart hook."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

HOOK_COMMAND = "contextly hook run"
HOOK_MATCHER = "startup|resume|clear|compact|fork"
HOOK_TIMEOUT = 10
SETTINGS_RELATIVE = Path(".claude") / "settings.json"


def settings_path(root: Path) -> Path:
    """Location of the shareable project settings file."""
    return root / SETTINGS_RELATIVE


def load_settings(path: Path) -> dict[str, Any]:
    """Load a settings file, returning an empty object when absent."""
    if not path.is_file():
        return {}

    data = json.loads(path.read_text())
    if not isinstance(data, dict):
        raise ValueError("settings file must contain a JSON object")
    return data


def write_settings(path: Path, settings: dict[str, Any]) -> None:
    """Write settings as stable, readable JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings, indent=2) + "\n")


def _session_groups(settings: dict[str, Any]) -> list[dict[str, Any]]:
    hooks = settings.get("hooks")
    if not isinstance(hooks, dict):
        return []
    groups = hooks.get("SessionStart")
    if not isinstance(groups, list):
        return []
    return [group for group in groups if isinstance(group, dict)]


def has_hook(settings: dict[str, Any]) -> bool:
    """True when our SessionStart handler is already configured."""
    for group in _session_groups(settings):
        handlers = group.get("hooks")
        if not isinstance(handlers, list):
            continue
        for handler in handlers:
            if isinstance(handler, dict) and handler.get("command") == HOOK_COMMAND:
                return True
    return False


def install_hook(settings: dict[str, Any]) -> bool:
    """Add our handler. Returns False when it is already present."""
    if has_hook(settings):
        return False

    hooks = settings.setdefault("hooks", {})
    if not isinstance(hooks, dict):
        raise ValueError("'hooks' must be a JSON object")

    groups = hooks.setdefault("SessionStart", [])
    if not isinstance(groups, list):
        raise ValueError("'hooks.SessionStart' must be a JSON array")

    groups.append({
        "matcher": HOOK_MATCHER,
        "hooks": [
            {
                "type": "command",
                "command": HOOK_COMMAND,
                "timeout": HOOK_TIMEOUT,
            }
        ],
    })
    return True


def uninstall_hook(settings: dict[str, Any]) -> bool:
    """Remove only our handler. Returns False when nothing changed."""
    hooks = settings.get("hooks")
    if not isinstance(hooks, dict):
        return False

    groups = hooks.get("SessionStart")
    if not isinstance(groups, list):
        return False

    changed = False
    kept_groups: list[Any] = []

    for group in groups:
        if not isinstance(group, dict):
            kept_groups.append(group)
            continue

        handlers = group.get("hooks")
        if not isinstance(handlers, list):
            kept_groups.append(group)
            continue

        kept = [
            handler
            for handler in handlers
            if not (
                isinstance(handler, dict)
                and handler.get("command") == HOOK_COMMAND
            )
        ]
        if len(kept) != len(handlers):
            changed = True
            if not kept:
                continue
            group = {**group, "hooks": kept}

        kept_groups.append(group)

    if not changed:
        return False

    if kept_groups:
        hooks["SessionStart"] = kept_groups
    else:
        hooks.pop("SessionStart", None)
        if not hooks:
            settings.pop("hooks", None)

    return True
