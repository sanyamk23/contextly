# contextly-cli

Generate compact context files for AI coding agents.

## Tech Stack
- **Python** (20 files)

## Architecture
Built with pip. Medium codebase (17 source files). Has 9 test files (2:1 source-to-test ratio).

## Key Entry Points
- `contextly/cli.py`

## Project Structure
```
├── .editorconfig
├── .github
│   ├── copilot-instructions.md
│   └── workflows
│       ├── tests.yml
│       └── update-context.yml
├── .gitignore
├── CONTRIBUTING.md
├── LICENSE
├── README.md
├── contextly
│   ├── __init__.py
│   ├── analyzer
│   │   ├── __init__.py
│   │   ├── ast_analyzer.py
│   │   ├── deps.py
│   │   ├── patterns.py
│   │   └── scanner.py
│   ├── cli.py
│   ├── cost
│   │   ├── __init__.py
│   │   └── estimator.py
│   ├── drift.py
│   ├── generator
│   │   ├── __init__.py
│   │   ├── context.py
│   │   ├── templates
│   │   │   ├── claude.md.j2
│   │   │   ├── copilot.j2
│   │   │   ├── cursor.j2
│   │   │   └── generic.j2
│   │   └── token_counter.py
│   ├── hooks.py
│   └── utils
│       ├── __init__.py
│       ├── git.py
│       └── ignore.py
├── examples
  ... and 17 more
```

## Dependencies
**pip**: 8 dependencies (3 optional)

### Core Dependencies
- `click` >=8.0
- `jinja2` >=3.0
- `rich` >=13.0
- `pathspec` >=0.11
- `tomli` >=2.0; python_version < '3.11'

## Code Conventions
- **Naming:** snake_case
- **Indentation:** 4 spaces
- **Quote style:** double
- **Type hints:** Yes
- **Docstrings:** Yes
- **Testing:** pytest

## Patterns
- General purpose project


## Testing
Test files: 9 files
Location: `tests`