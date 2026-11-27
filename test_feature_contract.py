"""Assignment #06 common test suite T1-T10 for the feature "add a course".

The cases run IN ORDER through the real command line, in one temporary folder,
starting from the same sample data as the low-code version:
Calculus (5 credits, 96%) and History (3 credits, 72%).
"""
import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

GPA_SCRIPT = str(Path(__file__).parent / "gpa.py")
SAMPLE = [{"name": "Calculus", "credits": 5, "percent": 96.0},
          {"name": "History", "credits": 3, "percent": 72.0}]

# (id, command arguments, expected exit code, expected text in output, courses after)
CASES = [
    ("T1 normal add", ["add", "Physics", "4", "88"], 0, "Added Physics\nGPA (KBTU 4.0 scale): 3.36", 3),
    ("T2 repeated add", ["add", "Physics", "4", "88"], 2, "course already added: Physics", 3),
    ("T3 repeated, other case/spaces", ["add", " physics ", "4", "88"], 2, "course already added: physics", 3),
    ("T4 credits 0", ["add", "Chemistry", "0", "80"], 2, "credits must be between 1 and 30", 3),
    ("T5 credits 31", ["add", "Chemistry", "31", "80"], 2, "credits must be between 1 and 30", 3),
    ("T6 percent 100.5", ["add", "Chemistry", "4", "100.5"], 2, "percent must be a number between 0 and 100", 3),
    ("T7 boundaries 1 credit, 100%", ["add", "Art", "1", "100"], 0, "Added Art\nGPA (KBTU 4.0 scale): 3.41", 4),
    ("T8 percent not a number", ["add", "Biology", "3", "abc"], 2, "percent must be a number between 0 and 100", 4),
    ("T9 empty name", ["add", "", "3", "80"], 2, "course name must be 1-40 characters", 4),
    ("T10 GPA on US scale", ["gpa", "--scale", "us"], 0, "GPA (US 4.0 scale): 3.23", 4),
]


@pytest.fixture(scope="module")
def folder(tmp_path_factory):
    path = tmp_path_factory.mktemp("contract")
    (path / "courses.json").write_text(json.dumps(SAMPLE))
    return path


@pytest.mark.parametrize("case_id, args, exit_code, expected, count", CASES, ids=[c[0].split()[0] for c in CASES])
def test_contract_case(folder, case_id, args, exit_code, expected, count):
    result = subprocess.run([sys.executable, GPA_SCRIPT, *args], cwd=folder,
                            capture_output=True, text=True, check=False)
    assert result.returncode == exit_code, case_id
    assert expected in result.stdout, case_id
    assert "Traceback" not in result.stderr
    stored = json.loads((folder / "courses.json").read_text())
    assert len(stored) == count
    # Review finding F7: the starting courses are never changed, and the added courses are stored exactly.
    assert stored[:2] == SAMPLE
    if count >= 3:
        assert stored[2] == {"name": "Physics", "credits": 4, "percent": 88.0}
    if count >= 4:
        assert stored[3] == {"name": "Art", "credits": 1, "percent": 100.0}


def test_name_length_boundaries(tmp_path):
    from gpa import add_course
    assert add_course([], "x" * 40, "3", "80")[0] == "ADDED"
    assert add_course([], "x" * 41, "3", "80")[0] == "INVALID_NAME"
    assert add_course([], "Math", "30", "0")[0] == "ADDED"


def test_add_course_does_not_change_input_list():
    from gpa import add_course
    # Review finding F8: deep copies, so a change inside a course dict would be noticed.
    courses = copy.deepcopy(SAMPLE)
    original = copy.deepcopy(SAMPLE)
    add_course(courses, "Physics", "4", "88")
    assert courses == original
