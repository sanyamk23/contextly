"""Tests for pyproject dependency parsing."""

from __future__ import annotations

from pathlib import Path

from contextly.analyzer.deps import analyze_dependencies


def write_pyproject(root: Path, body: str) -> None:
    (root / "pyproject.toml").write_text(body)


def names(deps) -> list[str]:
    return [dep.name for dep in deps]


def test_inline_dependency_array(tmp_path: Path) -> None:
    write_pyproject(
        tmp_path,
        '[project]\nname = "app"\n'
        'dependencies = ["fastapi>=0.100.0", "uvicorn[standard]>=0.20.0"]\n',
    )

    result = analyze_dependencies(tmp_path)

    assert result is not None
    assert names(result.dependencies) == ["fastapi", "uvicorn[standard]"]
    assert result.dependencies[1].version == ">=0.20.0"


def test_multiline_dependency_array(tmp_path: Path) -> None:
    write_pyproject(
        tmp_path,
        '[project]\nname = "app"\ndependencies = [\n'
        '  "click>=8.0",\n'
        '  "rich>=13.0",\n'
        "]\n",
    )

    result = analyze_dependencies(tmp_path)

    assert result is not None
    assert names(result.dependencies) == ["click", "rich"]


def test_optional_dependencies_are_dev(tmp_path: Path) -> None:
    write_pyproject(
        tmp_path,
        '[project]\nname = "app"\ndependencies = ["click>=8.0"]\n'
        "[project.optional-dependencies]\n"
        'dev = ["pytest>=7.0", "pytest-cov>=4.0"]\n',
    )

    result = analyze_dependencies(tmp_path)

    assert result is not None
    assert names(result.dependencies) == ["click"]
    assert names(result.dev_dependencies) == ["pytest", "pytest-cov"]


def test_requires_python(tmp_path: Path) -> None:
    write_pyproject(
        tmp_path,
        '[project]\nname = "app"\nrequires-python = ">=3.9"\n',
    )

    result = analyze_dependencies(tmp_path)

    assert result is not None
    assert result.python_version == "3.9"


def test_bracketed_extra_does_not_break_the_array(tmp_path: Path) -> None:
    write_pyproject(
        tmp_path,
        '[project]\nname = "app"\n'
        'dependencies = ["requests[socks]>=2.0", "httpx>=0.27"]\n',
    )

    result = analyze_dependencies(tmp_path)

    assert result is not None
    assert names(result.dependencies) == ["requests[socks]", "httpx"]


def test_invalid_toml_falls_back_to_requirements(tmp_path: Path) -> None:
    write_pyproject(tmp_path, "[project\nbroken = ")
    (tmp_path / "requirements.txt").write_text("flask>=3.0\n")

    result = analyze_dependencies(tmp_path)

    assert result is not None
    assert names(result.dependencies) == ["flask"]


def test_pyproject_without_project_table_is_empty(tmp_path: Path) -> None:
    write_pyproject(tmp_path, "[tool.black]\nline-length = 88\n")

    result = analyze_dependencies(tmp_path)

    assert result is not None
    assert result.dependencies == []
