# Hacker News, Show HN Post

Draft. Re-check the benchmark and test count immediately before posting, and
update the install line after `contextly-cli` is on PyPI.

## Title (copy this):
Show HN: contextly, a compact context file for AI coding sessions

## Body (copy this):

Hey HN,

Every Claude Code or Cursor session starts by reading source files to learn the
same project layout. On my repository that is 8,754 source tokens before the
first useful token of work.

contextly scans the repo once and writes a compact context document. On the same
repo it is 312 tokens, a 96.4% reduction measured with the tool's estimator on
2026-12-07, not a marketing number.

```bash
pip install git+https://github.com/sanyamk23/contextly.git
cd your-project
contextly generate
```

The output goes into CLAUDE.md, .cursorrules, .github/copilot-instructions.md,
or CONTEXT.md depending on the flag.

Key features:

- AST parsing for Python, regex extraction for JS/TS, Go, and Rust
- Convention, dependency, pattern, and test detection
- `contextly check --strict` for CI drift checks
- `contextly hook install` for a Claude Code SessionStart hook
- MIT license, 67 tests passing

The project is pre-release. It is not published under the name `contextly`
because that name belongs to another project, so the install is from source.

I would like feedback on where the analysis is wrong or shallow, especially on
non-Python repositories.

[0] https://github.com/sanyamk23/contextly
