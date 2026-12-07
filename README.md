<div align="center">

<img src="assets/logo.svg" width="440" alt="contextly"/>

<br/>

> **Every AI coding session starts by re-reading your entire codebase.**
> contextly replaces that with a compact brief: 312 tokens instead of 8,754
> on this repo, a measured 96.4% reduction.

> **Pre-release.** Not on PyPI or npm yet. The `contextly` name on both
> registries belongs to unrelated projects, so install from source with the
> command below.

<br/>

[![Status](https://img.shields.io/badge/status-pre--release-orange?style=for-the-badge)](#install)
[![Tests](https://github.com/sanyamk23/contextly/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/sanyamk23/contextly/actions/workflows/tests.yml)
[![License](https://img.shields.io/badge/license-MIT-7c3aed?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776ab?style=for-the-badge)](https://www.python.org/)

[Get Started](#-get-started-in-30-seconds) · [How It Works](#-how-it-works) · [Cost Calculator](#-see-exactly-how-much-you-save) · [CI Integration](#-keep-it-fresh-with-ci)

</div>

---

## The re-reading problem

<br/>

<table>
<tr>
<td width="50%" valign="top">

### Without contextly

Every session starts from the source tree. The agent reads files to learn the
layout, conventions, and entry points again.

On this repository that is **8,754 source tokens** across 17 source files,
counted with the estimator in `contextly/cost/estimator.py`.

44 files, 2,291 source lines, read again before the first useful token of work.

</td>
<td width="50%" valign="top">

### With contextly

```
$ contextly generate
  Found 44 files (17 source, 9 tests)
  Generated CLAUDE.md
  Context tokens: 312

$ contextly check
  Found CLAUDE.md
  Fresh
```

**One command. Every session.**
The agent reads a **312-token** brief with the same structure, conventions, and
entry points.

**96.4% fewer context tokens**, measured on 2026-12-07.

</td>
</tr>
</table>

The baseline is the first 30 source files, which is what `contextly cost`
counts. A larger repository produces a larger baseline; a smaller one produces
a smaller baseline. Run `contextly cost` on your own project for its numbers.

---

## See Exactly How Much You Save

<br/>

<div align="center">

<img src="assets/terminal-demo.svg" width="680" alt="contextly terminal demo"/>

</div>

<br/>

Measured on this repository on 2026-12-07: 8,754 source tokens against a
312-token generated brief. Costs use the published input prices in
`contextly/cost/estimator.py` (USD per 1M tokens, early 2026). Output tokens,
prompt caching, and subscription pricing are not included.

<table>
<tr>
<th>Provider</th>
<th>Without Contextly</th>
<th>With Contextly</th>
<th>Saved</th>
<th>Monthly (10 sessions)</th>
</tr>
<tr>
<td><strong>Claude Opus 4</strong></td>
<td>$0.1313</td>
<td>$0.0047</td>
<td style="color:#22c55e;font-weight:bold">96.4%</td>
<td style="color:#22c55e;font-weight:bold">$1.27</td>
</tr>
<tr>
<td><strong>Claude Sonnet 4</strong></td>
<td>$0.0263</td>
<td>$0.0009</td>
<td style="color:#22c55e;font-weight:bold">96.4%</td>
<td style="color:#22c55e;font-weight:bold">$0.25</td>
</tr>
<tr>
<td><strong>GPT-4o</strong></td>
<td>$0.0219</td>
<td>$0.0008</td>
<td style="color:#22c55e;font-weight:bold">96.4%</td>
<td style="color:#22c55e;font-weight:bold">$0.21</td>
</tr>
<tr>
<td><strong>GPT-4.1</strong></td>
<td>$0.0175</td>
<td>$0.0006</td>
<td style="color:#22c55e;font-weight:bold">96.4%</td>
<td style="color:#22c55e;font-weight:bold">$0.17</td>
</tr>
<tr>
<td><strong>Gemini 2.5 Pro</strong></td>
<td>$0.0109</td>
<td>$0.0004</td>
<td style="color:#22c55e;font-weight:bold">96.4%</td>
<td style="color:#22c55e;font-weight:bold">$0.11</td>
</tr>
<tr>
<td><strong>Claude Haiku 3.5</strong></td>
<td>$0.0070</td>
<td>$0.0002</td>
<td style="color:#22c55e;font-weight:bold">96.4%</td>
<td style="color:#22c55e;font-weight:bold">$0.07</td>
</tr>
</table>

<br/>

### Team Scale

Claude Sonnet 4 input pricing, 20 sessions per day, 30 days.

| Team Size | Sessions/Month | Monthly Cost (Before) | Monthly Cost (After) | **You Save** |
|---|---|---|---|---|
| 1 dev | 600 | $15.76 | $0.56 | **$15.20/mo** |
| 5 devs | 3,000 | $78.79 | $2.81 | **$75.98/mo** |
| 10 devs | 6,000 | $157.57 | $5.62 | **$151.96/mo** |
| 20 devs | 12,000 | $315.14 | $11.23 | **$303.91/mo** |

---

## How It Works

<br/>

```mermaid
flowchart LR
    A["📂 Scan"] -->|walk tree, respect .gitignore| B["🔍 Analyze"]
    B -->|AST parsing, pattern detection| C["📝 Generate"]
    C --> D["CLAUDE.md\n.cursorrules\ncopilot instructions"]

    style A fill:#1e1b4b,stroke:#818cf8,color:#e2e8f0
    style B fill:#1e1b4b,stroke:#818cf8,color:#e2e8f0
    style C fill:#1e1b4b,stroke:#818cf8,color:#e2e8f0
    style D fill:#312e81,stroke:#a78bfa,color:#e2e8f0
```

<br/>

contextly doesn't just list your files. It does **real analysis**:

| Layer | What it detects |
|---|---|
| **Structure** | Directory tree, entry points, file categorization (source/test/config/doc) |
| **Code** | Python AST parsing, JS/TS regex extraction: classes, functions, decorators, imports |
| **Conventions** | Naming style, indentation, quotes, type hints, docstrings |
| **Dependencies** | pyproject.toml, package.json, Cargo.toml, go.mod, Gemfile, with versions |
| **Patterns** | Frameworks (Flask, FastAPI, Express), architecture (MVC, Service/Repository, Middleware) |
| **Testing** | Framework detection (pytest, jest), test location, source-to-test ratio |
| **Gotchas** | Missing tests, large files, multi-language complexity, heavy config |

---

## Get Started in 30 Seconds

<br/>

### 1. Install

```bash
pip install git+https://github.com/sanyamk23/contextly.git
```

### 2. Generate

```bash
cd your-project
contextly generate
```

### 3. Use

The generated file is auto-detected by your AI tool. Done.

<br/>

### Quick Start by Tool

<table>
<tr>
<td width="25%" align="center">

**Claude Code**

`contextly generate`

→ `CLAUDE.md`

</td>
<td width="25%" align="center">

**Cursor**

`contextly generate -f cursor`

→ `.cursorrules`

</td>
<td width="25%" align="center">

**Copilot**

`contextly generate -f copilot`

→ `.github/copilot-instructions.md`

</td>
<td width="25%" align="center">

**Any AI Tool**

`contextly generate -f generic`

→ `CONTEXT.md`

</td>
</tr>
</table>

<br/>

### Quick Start by Language

<br/>

<details>
<summary><strong>Python (FastAPI / Django / Flask)</strong></summary>

```bash
pip install git+https://github.com/sanyamk23/contextly.git
cd my-python-app
contextly generate           # → CLAUDE.md
contextly cost               # see savings
```

contextly detects: pyproject.toml deps, snake_case conventions, pytest, async patterns.

</details>

<details>
<summary><strong>TypeScript / JavaScript (Next.js / Express / React)</strong></summary>

```bash
pip install git+https://github.com/sanyamk23/contextly.git     # (source install, npm package is unrelated)
cd my-js-app
contextly generate -f cursor  # → .cursorrules
```

contextly detects: package.json deps, ES modules, Jest/Vitest, React patterns.

</details>

<details>
<summary><strong>Go</strong></summary>

```bash
pip install git+https://github.com/sanyamk23/contextly.git
cd my-go-app
contextly generate -f generic
```

contextly detects: go.mod deps, Go conventions, test patterns.

</details>

<details>
<summary><strong>Rust</strong></summary>

```bash
pip install git+https://github.com/sanyamk23/contextly.git
cd my-rust-app
contextly generate -f generic
```

contextly detects: Cargo.toml deps, Rust edition, module structure.

</details>

---

## Keep It Fresh with CI

<br/>

Add this GitHub Action to auto-update context files on every push:

```yaml
# .github/workflows/update-context.yml
name: Update AI Context
on:
  push:
    branches: [main]
permissions:
  contents: write
jobs:
  update:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.12' }
      - run: pip install git+https://github.com/sanyamk23/contextly.git
      - run: contextly generate
      - run: contextly generate -f cursor
      - run: contextly generate -f copilot
      - name: Commit if changed
        run: |
          git config user.name "github-actions[bot]"
          git add CLAUDE.md .cursorrules .github/copilot-instructions.md
          git diff --cached --quiet || git commit -m "chore: update AI context [skip ci]"
          git push
```

<br/>

Your context files stay up to date automatically. Every developer on your team benefits.

---

## Keep Claude Code Fresh with a Hook

<br/>

`contextly check --strict` compares the context file against the newest source
commit and verifies that every listed entry point still exists. Wire it into a
Claude Code `SessionStart` hook so a stale brief is reported before the first
prompt:

```bash
contextly hook install
```

This writes a handler to `.claude/settings.json` without touching your other
hooks. At session start it prints nothing when the file is fresh, and a short
warning when it is not. Remove it with `contextly hook uninstall`.

---

## Full Command Reference

<br/>

<table>
<tr>
<td width="50%">

**Core Commands**

| Command | Description |
|---|---|
| `contextly generate` | Generate CLAUDE.md |
| `contextly generate -f cursor` | Generate .cursorrules |
| `contextly generate -f copilot` | Generate Copilot instructions |
| `contextly generate -f generic` | Generate CONTEXT.md |
| `contextly generate -o path.md` | Custom output path |

</td>
<td width="50%">

**Analysis & Reporting**

| Command | Description |
|---|---|
| `contextly analyze` | Detailed codebase report |
| `contextly analyze --json` | Report as JSON (for CI) |
| `contextly cost` | Token cost breakdown |
| `contextly cost --team` | Team-wide estimates |
| `contextly check` | Verify context freshness |
| `contextly check --strict` | Exit 1 on drift, for CI |
| `contextly hook install` | Add a Claude Code SessionStart hook |
| `contextly hook run` | Report drift to Claude Code |
| `contextly hook uninstall` | Remove the hook |

</td>
</tr>
</table>

---

## Example Output

<br/>

<details>
<summary><strong>See generated CLAUDE.md for a FastAPI project</strong></summary>

```markdown
# my-api

A REST API for managing user accounts and authentication.

## Tech Stack
- **Python** (15 files)
- **TypeScript** (8 files)

## Architecture
Built with pip. Medium codebase (15 source files).
Uses FastAPI web application. Service/Repository pattern.

## Key Entry Points
- `app/main.py`
- `cli.py`

## Project Structure
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   └── routes/
├── tests/
├── pyproject.toml
└── README.md

## Dependencies
**pip**: 12 dependencies (3 dev)
- `fastapi` >=0.100.0
- `uvicorn` >=0.20.0
- `sqlalchemy` >=2.0

## Code Conventions
- **Naming:** snake_case
- **Indentation:** 4 spaces
- **Quote style:** double
- **Type hints:** Yes
- **Docstrings:** Yes

## Patterns
- FastAPI web application
- Service/Repository pattern

## Testing
Framework: pytest | Files: 12 | Location: tests
```

</details>

---

## Supported Languages

<br/>

| Language | AST Analysis | Dependency Files |
|---|---|---|
| **Python** | Full (ast module) | pyproject.toml, requirements.txt, setup.py |
| **JavaScript / TypeScript** | Regex-based | package.json |
| **Go** | Regex-based | go.mod |
| **Rust** | Regex-based | Cargo.toml |
| **Ruby** | n/a | Gemfile |
| **Java / Kotlin** | n/a | n/a |
| **C / C++** | n/a | n/a |

---

## Contributing

<br/>

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).

```bash
git clone https://github.com/sanyamk23/contextly.git
cd contextly
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

### Roadmap

- [x] Claude Code `SessionStart` hook with drift detection
- [ ] Incremental context updates (diff-based merging)
- [ ] VS Code extension
- [ ] Monorepo workspace support
- [ ] Language-specific deep analysis (Go, Rust, Java)
- [ ] Team context sharing registry
- [ ] Pre-commit hook integration
- [ ] `contextly watch`: auto-regenerate on file changes

---

## License

MIT. See [LICENSE](LICENSE)

<br/>

---

<div align="center">

<img src="assets/icon.svg" width="40" alt="contextly"/>

**Stop re-explaining your codebase.**

```bash
pip install git+https://github.com/sanyamk23/contextly.git && contextly generate
```

<br/>

[![Star History Chart](https://api.star-history.com/svg?repos=sanyamk23/contextly&type=Date)](https://star-history.com/#sanyamk23/contextly&Date)

</div>
