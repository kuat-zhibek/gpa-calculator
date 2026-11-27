# GPA Calculator

A small command line tool to calculate a credit-weighted GPA from course percentages.
Data is stored locally in `courses.json` (created in the current folder, ignored by git).

## Usage

```
python gpa.py add Math 5 96        # name (1-40 chars), credits (1-30), percent (0-100); prints new GPA
python gpa.py list
python gpa.py gpa                  # KBTU 4.0 scale (default)
python gpa.py gpa --scale us       # US 4.0 scale
```

Supported scales: `kbtu`, `us`. Grade tables are listed in `AGENTS.md` (AC1, AC2).

Adding a course with the same name again (ignoring case and spaces) is rejected.
Invalid input (empty or too long name, credits outside 1-30 or not a whole number,
percent outside 0-100 or not a number, percent outside 0-100, unknown scale) is rejected
with a message and exit code 2. If `courses.json` is not valid JSON, the tool stops
with a clear error and does not change the file.

## Project layout

- `gpa.py` — sections: input validation (`parse_course_input`), core logic (`add_course`, `calculate_gpa`, grading scales), storage, user-facing output (CLI)
- `test_gpa.py` — pytest tests (unit tests and CLI tests)
- `test_feature_contract.py` — Assignment #06 common test suite T1-T10 (runs the real CLI)
- `FEATURE_CONTRACT.md` — Assignment #06 feature contract (inputs, outputs, AC, tests)
- `low-code/` — Appsmith version of the same feature (JS Object source)
- `AGENTS.md` — instructions and boundaries for AI coding agents

## Development checks

```
python -m pip install -r requirements.txt
python -m pip install ruff mypy
python -m pytest -v
python -m ruff check .
python -m mypy gpa.py
```
