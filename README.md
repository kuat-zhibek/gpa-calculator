# GPA Calculator

A small command line tool to calculate a credit-weighted GPA from course percentages.
Data is stored locally in `courses.json` (created in the current folder, ignored by git).

## Usage

```
python gpa.py add Math 5 96        # name, credits (1-30), percent (0-100)
python gpa.py list
python gpa.py gpa                  # KBTU 4.0 scale (default)
python gpa.py gpa --scale us       # US 4.0 scale
```

Supported scales: `kbtu`, `us`. Grade tables are listed in `AGENTS.md` (AC1, AC2).

Invalid input (credits outside 1-30, percent outside 0-100, unknown scale) is rejected
with a message and exit code 2. If `courses.json` is not valid JSON, the tool stops
with a clear error and does not change the file.

## Project layout

- `gpa.py` — grading scales (`GradingScale` objects), GPA calculation, JSON storage, CLI
- `test_gpa.py` — pytest tests (unit tests and CLI tests)
- `AGENTS.md` — instructions and boundaries for AI coding agents

## Development checks

```
python -m pip install -r requirements.txt
python -m pip install ruff mypy
python -m pytest -v
python -m ruff check .
python -m mypy gpa.py
```
