import subprocess
import sys
from pathlib import Path

import pytest

from gpa import calculate_gpa, letter_to_points, percent_to_letter, validate_course


def test_percent_to_letter_kbtu():
    assert percent_to_letter(96, "kbtu") == "A"
    assert percent_to_letter(91, "kbtu") == "A-"
    assert percent_to_letter(40, "kbtu") == "F"


def test_percent_to_letter_us():
    assert percent_to_letter(85, "us") == "B"


def test_letter_to_points():
    assert letter_to_points("B+", "kbtu") == 3.33


def test_calculate_gpa():
    courses = [
        {"name": "Math", "credits": 5, "percent": 96},
        {"name": "History", "credits": 3, "percent": 82},
    ]
    gpa = calculate_gpa(courses, "kbtu")
    assert round(gpa, 2) == 3.62


def test_kbtu_band_boundaries():
    # AC1: lowest percent of each KBTU band and one step below it
    expected = [(95, "A"), (90, "A-"), (85, "B+"), (80, "B"), (75, "B-"), (70, "C+"),
                (65, "C"), (60, "C-"), (55, "D+"), (50, "D"), (49.9, "F")]
    for percent, letter in expected:
        assert percent_to_letter(percent, "kbtu") == letter


def test_us_band_boundaries():
    # AC2
    expected = [(90, "A"), (89.9, "B"), (80, "B"), (70, "C"), (60, "D"), (59.9, "F")]
    for percent, letter in expected:
        assert percent_to_letter(percent, "us") == letter


# --- Mitigation 1 (risk R1): invalid credits / percent ---

GPA_SCRIPT = str(Path(__file__).parent / "gpa.py")


def run_cli(tmp_path, *args):
    return subprocess.run([sys.executable, GPA_SCRIPT, *args], check=False, cwd=tmp_path,
                          capture_output=True, text=True)


@pytest.mark.parametrize("credits, percent", [(0, 90), (-3, 70), (31, 80), (5, -1), (5, 150)])
def test_validate_course_rejects_out_of_range(credits, percent):
    with pytest.raises(ValueError):
        validate_course(credits, percent)


def test_validate_course_accepts_boundaries():
    validate_course(1, 0)
    validate_course(30, 100)


def test_gpa_never_exceeds_scale_with_bad_stored_data():
    courses = [{"name": "Physics", "credits": 5, "percent": 150},
               {"name": "Art", "credits": -3, "percent": 70}]
    with pytest.raises(ValueError):
        calculate_gpa(courses, "kbtu")


def test_cli_add_rejects_negative_credits(tmp_path):
    result = run_cli(tmp_path, "add", "Art", "-3", "70")
    assert result.returncode == 2
    assert "credits must be between 1 and 30" in result.stdout
    assert not (tmp_path / "courses.json").exists()


# --- Mitigation 2 (risk R2): empty or corrupted data, unknown scale ---

def test_cli_gpa_with_no_courses_shows_message(tmp_path):
    result = run_cli(tmp_path, "gpa")
    assert result.returncode == 0
    assert "No courses yet" in result.stdout
    assert "Traceback" not in result.stderr


def test_cli_corrupted_file_gives_clear_error_and_is_not_overwritten(tmp_path):
    broken = '{"broken": '
    (tmp_path / "courses.json").write_text(broken)
    for args in (["list"], ["gpa"], ["add", "Math", "5", "96"]):
        result = run_cli(tmp_path, *args)
        assert result.returncode == 2
        assert "not valid JSON" in result.stdout
        assert "Traceback" not in result.stderr
    assert (tmp_path / "courses.json").read_text() == broken


def test_cli_unknown_scale_is_rejected_by_argparse(tmp_path):
    result = run_cli(tmp_path, "gpa", "--scale", "ects")
    assert result.returncode == 2
    assert "invalid choice" in result.stderr
    assert "Traceback" not in result.stderr


def test_cli_normal_output_format_unchanged(tmp_path):
    # AC4: output for valid input is the same as in the baseline
    run_cli(tmp_path, "add", "Math", "5", "96")
    run_cli(tmp_path, "add", "History", "3", "82")
    assert run_cli(tmp_path, "list").stdout == "Math - 5 credits - 96.0%\nHistory - 3 credits - 82.0%\n"
    assert run_cli(tmp_path, "gpa").stdout == "GPA (KBTU 4.0 scale): 3.62\n"
    assert run_cli(tmp_path, "gpa", "--scale", "us").stdout == "GPA (US 4.0 scale): 3.62\n"
