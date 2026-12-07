"""Tests for convention detection."""

from __future__ import annotations

from pathlib import Path

from contextly.analyzer.patterns import detect_conventions
from contextly.analyzer.scanner import FileInfo, ScanResult


def make_scan(tmp_path: Path, content: str, name: str = "app.py") -> ScanResult:
    path = tmp_path / name
    path.write_text(content)
    info = FileInfo(
        path=path,
        relative_path=name,
        size=len(content),
        category="source",
        language="Python",
    )
    return ScanResult(
        root=tmp_path,
        files=[info],
        source_files=[info],
        total_files=1,
        total_source_lines=len(content.splitlines()),
    )


def test_split_call_is_not_jest_style(tmp_path: Path) -> None:
    scan = make_scan(tmp_path, "def words(text):\n    return text.split()\n")

    assert detect_conventions(scan).testing_style is None


def test_jest_style_is_detected(tmp_path: Path) -> None:
    scan = make_scan(
        tmp_path,
        "describe('app', () => {\n  it('works', () => {});\n});\n",
        name="app.test.js",
    )

    assert detect_conventions(scan).testing_style == "jest-style"


def test_pytest_style_is_detected(tmp_path: Path) -> None:
    scan = make_scan(tmp_path, "def test_words():\n    assert True\n")

    assert detect_conventions(scan).testing_style == "pytest"
