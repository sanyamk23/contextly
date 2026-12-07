# Twitter/X Launch Thread

Draft. Re-check the benchmark and test count immediately before posting, and
update the install line after `contextly-cli` is on PyPI.

## Tweet 1 (hook):
Your AI coding tool re-reads your codebase every session.

On my repo that is 8,754 source tokens before the first useful token of work.

contextly turns it into a 312-token brief. 96.4% less context, measured on
2026-12-07.

🧵

## Tweet 2 (problem):
Every Claude Code or Cursor session starts the same way:

1. Read the config files
2. Read the main modules
3. Read the tests
4. Read the dependency files
5. Guess the conventions
6. Finally answer your question

Steps 1 to 5 repeat every session.

## Tweet 3 (solution):
contextly analyzes the repo once and writes a compact context file:

- Architecture and entry points
- Naming, indentation, quote style
- Dependencies with versions
- Detected frameworks and patterns
- Missing tests and other gotchas

The file lives in the repo. Every session starts from it.

## Tweet 4 (demo):
```bash
pip install git+https://github.com/sanyamk23/contextly.git
cd your-project
contextly generate
```

Measured on the contextly repo, 2026-12-07:
- Source tokens: 8,754
- Context file tokens: 312
- Reduction: 96.4%

`contextly cost` repeats the math with current provider prices.

## Tweet 5 (multi-tool):
Output formats:
- Claude Code: CLAUDE.md
- Cursor: .cursorrules
- GitHub Copilot: .github/copilot-instructions.md
- Any tool: CONTEXT.md

Plus `contextly check --strict` for CI and a Claude Code SessionStart hook that
reports drift before the first prompt.

## Tweet 6 (CTA):
Open source. MIT. 67 tests passing. Pre-release, install from source.

https://github.com/sanyamk23/contextly

What should the brief include that it does not?
