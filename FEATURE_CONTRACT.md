# Assignment #06 feature contract: "Add a course and see the updated GPA"

The same contract is used for the code-based version (`gpa.py`, Python CLI) and the
low-code version (Appsmith app, `low-code/appsmith-Gpa.js`).

## User, problem, feature, scope

**User.** A university student who wants to track their own grades during a semester.

**Problem.** The student knows the percent they got in each course, but the GPA depends on
the grading scale and on credits. Doing this by hand is slow and easy to get wrong. The
Assignment #05 version could already add courses, but it accepted the same course twice
(which silently changes the GPA). It also gave Python's own error for text like `abc`
instead of a clear message.

**Feature.** Add one course (name, credits, percent). The app either accepts the course
and shows the new credit-weighted GPA, or rejects it with one clear reason. A repeated
add of the same course is rejected, so a double click or repeated command cannot count a
course twice. The GPA can be shown on the KBTU or US 4.0 scale.

**Scope.** One student and local data only. There is no login, no server and no real
student records; the sample data is fictional. Out of scope: editing or deleting courses,
semesters, and retake rules. The grade tables from Assignment #05 (AC1, AC2 in
`AGENTS.md`) stay unchanged.

## Inputs

| Input | Format | Rule |
| --- | --- | --- |
| Course name | text | 1-40 characters after trimming spaces |
| Credits | text | whole number 1-30 |
| Percent | text | number 0-100 (decimals allowed) |
| Scale (for GPA display) | `kbtu` / `us` | default `kbtu` |

## Outputs

| reason code | Message | Course list |
| --- | --- | --- |
| ADDED | `Added <name>` + `GPA (KBTU 4.0 scale): <gpa>` | course appended |
| DUPLICATE_COURSE | `Error: course already added: <name>` | unchanged |
| INVALID_NAME | `Error: course name must be 1-40 characters` | unchanged |
| INVALID_CREDITS | `Error: credits must be between 1 and 30 (whole number), got <value>` | unchanged |
| INVALID_PERCENT | `Error: percent must be a number between 0 and 100, got <value>` | unchanged |

Order of checks: name → credits → percent → duplicate. Duplicate names are compared
ignoring upper/lower case and surrounding spaces. GPA = sum(points x credits) / sum(credits),
rounded to 2 decimals.

## Acceptance criteria

- **AC1** A valid course is added and the new GPA is shown, rounded to 2 decimals.
- **AC2** Adding a course with the same name again is rejected with `DUPLICATE_COURSE`; the list and GPA do not change.
- **AC3** Credits outside 1-30 or not a whole number are rejected with `INVALID_CREDITS`.
- **AC4** Percent outside 0-100 or not a number is rejected with `INVALID_PERCENT`.
- **AC5** An empty name or a name longer than 40 characters is rejected with `INVALID_NAME`.
- **AC6** No rejected input changes the stored data, and no input causes a crash or stack trace.

## Example data (fictional)

Starting courses: **Calculus** 5 credits 96% (A, 4.0) and **History** 3 credits 72% (C+, 2.33).
Starting GPA: (4.0x5 + 2.33x3) / 8 = **3.37** (KBTU).

## Common test suite (run in order from the example data)

| ID | Type | Input (name / credits / percent) | Expected |
| --- | --- | --- | --- |
| T1 | normal | Physics / 4 / 88 | ADDED, GPA 3.36 |
| T2 | repeated operation | Physics / 4 / 88 | DUPLICATE_COURSE, still 3 courses |
| T3 | repeated operation (case, spaces) | ` physics ` / 4 / 88 | DUPLICATE_COURSE |
| T4 | boundary (below min) | Chemistry / 0 / 80 | INVALID_CREDITS |
| T5 | boundary (above max) | Chemistry / 31 / 80 | INVALID_CREDITS |
| T6 | boundary (above max) | Chemistry / 4 / 100.5 | INVALID_PERCENT |
| T7 | boundary (min credits, max percent) | Art / 1 / 100 | ADDED, GPA 3.41 |
| T8 | invalid input | Biology / 3 / abc | INVALID_PERCENT |
| T9 | invalid input / error feedback | (empty) / 3 / 80 | INVALID_NAME |
| T10 | normal (other scale) | show GPA, scale `us` | GPA (US 4.0 scale): 3.23, 4 courses |

Hand check: T1 (20 + 6.99 + 3.33x4) / 12 = 40.31 / 12 = 3.359 -> 3.36.
T7 (40.31 + 4) / 13 = 3.408 -> 3.41. T10 US: (4x5 + 2x3 + 3x4 + 4x1) / 13 = 42 / 13 = 3.23.
