# AGENTS.md — GPA Calculator

## Purpose
Small command line tool for students: store courses (name, credits, percent)
in a local JSON file and calculate a credit-weighted GPA on the KBTU or US 4.0 scale.
Personal, non-sensitive project. Fictional or own course data only.

## Architecture
- `gpa.py` — everything: grading scales, GPA calculation, JSON storage, CLI (argparse).
- `test_gpa.py` — pytest unit tests.
- `courses.json` — local data file, created at runtime, ignored by git.
- No database, no network, no login, no third-party runtime dependencies.

## Setup
```
python -m pip install -r requirements.txt
```
Python 3.10+.

## Safe commands (allowed without asking)
- `python -m pytest -v`
- `python -m ruff check .`
- `python -m mypy gpa.py`
- `python -m compileall -q .`
- `python gpa.py <add|list|gpa> ...` in a temporary folder only

## Acceptance criteria (must stay true after every change)
- AC1 KBTU scale: percent → letter → points follows the KBTU table
  (A 95–100 = 4.0, A- 90–94 = 3.67, B+ 85–89 = 3.33, B 80–84 = 3.0, B- 75–79 = 2.67,
  C+ 70–74 = 2.33, C 65–69 = 2.0, C- 60–64 = 1.67, D+ 55–59 = 1.33, D 50–54 = 1.0, F < 50 = 0).
- AC2 US scale: A ≥ 90 = 4.0, B ≥ 80 = 3.0, C ≥ 70 = 2.0, D ≥ 60 = 1.0, F = 0.
- AC3 GPA is the credit-weighted average of grade points, shown rounded to 2 decimals.
- AC4 CLI commands `add`, `list`, `gpa --scale` keep their names, arguments and output format.
- AC5 Existing `courses.json` files keep loading without migration.

## Coding conventions
- Plain Python, standard library only at runtime; small functions; type hints on new code.
- Business logic stays out of `main()`; `main()` only parses arguments and prints.
- At most one design pattern, and only with a concrete maintainability reason.

## Test expectations
- Run pytest, ruff and mypy before proposing any change; paste the real output.
- Every bug fix comes with a regression test.
- Never claim a test passed unless it was actually executed.

## Forbidden actions
- No secrets, tokens, API keys or real personal data in code, tests or data files.
- No deployment, publishing to PyPI or pushes to `main` without human approval.
- No destructive commands (`rm -rf`, `git push --force`, `git reset --hard`, deleting `courses.json` outside a temp folder).
- No new or upgraded dependencies without approval.
- No changes to the grade tables (AC1, AC2) unless the human explicitly asks.

## Review gate
A human reviews every diff and the test output before it is committed.
Unrelated refactoring is rejected.
