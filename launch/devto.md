# Dev.to Article

Draft. Re-check the benchmark and test count immediately before posting, and
update the install line after `contextly-cli` is on PyPI.

## Title:
Your AI Tools Re-Read Your Codebase Every Session. Here Is the Measured Cost.

## Tags:
python, ai, productivity, open-source

## Body:

Every Claude Code, Cursor, or Copilot session starts by loading source files so
the model can learn the project layout, conventions, and entry points. That work
repeats every session.

On the contextly repository, the source files total 8,754 tokens by the tool's
own estimator. The generated context file is 312 tokens. That is a 96.4%
reduction, measured on 2026-12-07, not estimated from a hypothetical repo.

### How It Works

```bash
pip install git+https://github.com/sanyamk23/contextly.git
cd your-project
contextly generate
```

It scans the project, analyzes the code, and writes CLAUDE.md, .cursorrules,
.github/copilot-instructions.md, or CONTEXT.md.

### What Gets Analyzed

- AST parsing for Python: classes, functions, decorators, imports
- Convention detection: naming, indentation, quote style, type hints
- Dependency analysis: pyproject.toml, package.json, Cargo.toml, go.mod, Gemfile
- Pattern detection: Flask, FastAPI, Express, service and repository layouts
- Entry point detection
- Gotchas: missing tests, large files, multi-language complexity

### Results

Measured on the contextly repo:

| Metric | Value |
|---|---|
| Source tokens | 8,754 |
| Context file tokens | 312 |
| Reduction | 96.4% |
| Files scanned | 44 |
| Source lines | 2,291 |

`contextly cost` counts up to the first 30 source files. This repo has 17,
so the baseline is the full source set. A different repository will produce different numbers. Run
`contextly cost` to get yours.

### Cost Breakdown by Provider

Input pricing from `contextly/cost/estimator.py`, USD per 1M tokens, early 2026.

| Provider | Without Context | With Context | Saved |
|---|---|---|---|
| Claude Opus 4 | $0.1313 | $0.0047 | 96.4% |
| Claude Sonnet 4 | $0.0263 | $0.0009 | 96.4% |
| GPT-4o | $0.0219 | $0.0008 | 96.4% |
| Gemini 2.5 Pro | $0.0109 | $0.0004 | 96.4% |

### CI Integration

```yaml
# .github/workflows/context-check.yml
name: Context Check
on:
  push:
    branches: [main]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - run: pip install git+https://github.com/sanyamk23/contextly.git
      - run: contextly check --strict
```

`contextly check --strict` exits 1 when the context file predates the newest
source commit or a listed entry point no longer exists.

### Claude Code Integration

```bash
contextly hook install
```

This writes a SessionStart handler to .claude/settings.json. At session start it
prints a short drift warning, or nothing when the file is fresh. Remove it with
`contextly hook uninstall`.

### What's Next

- Incremental context updates
- Deeper Go, Rust, and Java analysis
- Monorepo support
- A reproducible benchmark script in the repo

### Try It Out

```bash
pip install git+https://github.com/sanyamk23/contextly.git
cd your-project
contextly generate
contextly cost
```

GitHub: https://github.com/sanyamk23/contextly

What other sources of repeated context should the brief include?
