# sample-api

A tiny service used to demonstrate contextly output.

## Tech Stack
- **Python** (5 files)

## Architecture
Built with pip. Small codebase (5 source files). Uses fastapi web application. Has 1 test file (5:1 source-to-test ratio).

## Key Entry Points
- `app/main.py`

## Project Structure
```
├── README.md
├── app
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   └── routes
│       ├── __init__.py
│       └── users.py
├── pyproject.toml
└── tests
    └── test_users.py
```

## Dependencies
**pip**: 3 dependencies

### Core Dependencies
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


## Testing
Test files: 1 file
Location: `tests`