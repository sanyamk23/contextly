# Reddit, r/programming Post

Draft. Re-check the benchmark and test count immediately before posting, and
update the install line after `contextly-cli` is on PyPI.

## Title:
I built contextly: a compact context file instead of re-reading the whole repo every session

## Body:

**The problem:** every Claude Code, Cursor, or Copilot session starts by reading
source files to learn the same layout, conventions, and entry points. On my
repository that is 8,754 source tokens across 17 source files, counted by the
tool's own estimator.

**What contextly does:**

1. Scans the codebase, respecting .gitignore
2. Parses Python with AST and JS/TS with regexes
3. Detects conventions, test frameworks, dependencies, patterns
4. Writes a compact context document, 312 tokens on this repo

**Measured on the contextly repo, 2026-12-07:**
- Source tokens: 8,754
- Context file tokens: 312
- Reduction: 96.4%

**Supported tools:**
- `contextly generate` writes CLAUDE.md
- `contextly generate -f cursor` writes .cursorrules
- `contextly generate -f copilot` writes .github/copilot-instructions.md
- `contextly generate -f generic` writes CONTEXT.md

**Install (pre-release, source only):**

```bash
pip install git+https://github.com/sanyamk23/contextly.git
```

**Other commands:**
- `contextly cost` shows per-provider estimates
- `contextly check --strict` exits 1 on drift, for CI
- `contextly hook install` adds a Claude Code SessionStart hook

GitHub: https://github.com/sanyamk23/contextly

Feedback I am looking for:

1. What should the brief include that it does not?
2. Which language support is missing?
3. What edge cases break the scan?
