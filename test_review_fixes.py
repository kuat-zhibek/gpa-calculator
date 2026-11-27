"""Regression tests for the Assignment #06 agentic code review findings (F1-F5)."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

import gpa

GPA_SCRIPT = str(Path(__file__).parent / "gpa.py")


def run_cli(folder, *args):
    return subprocess.run([sys.executable, GPA_SCRIPT, *args], cwd=folder,
                          capture_output=True, text=True, check=False)


@pytest.mark.parametrize("content", [
    "[null]",                                              # F1: not a course object
    '[{"name": "Math"}]',                                   # F1: missing fields
    '[{"name": "Old", "credits": 31, "percent": 80}]',      # F1/F4: credits out of range
    '[{"name": "Old", "credits": "5", "percent": 80}]',     # F1: wrong type
])
def test_invalid_stored_course_gives_clear_error_and_file_unchanged(tmp_path, content):
    data_file = tmp_path / "courses.json"
    data_file.write_text(content)
    result = run_cli(tmp_path, "add", "Physics", "4", "88")
    assert result.returncode == 2
    assert "is not a valid course" in result.stdout
    assert "Traceback" not in result.stderr
    assert data_file.read_text() == content


def test_unreadable_file_gives_clear_error(tmp_path):
    # F2: invalid UTF-8 bytes
    data_file = tmp_path / "courses.json"
    data_file.write_bytes(b"\xff\xfe")
    result = run_cli(tmp_path, "list")
    assert result.returncode == 2
    assert "cannot be read" in result.stdout
    assert "Traceback" not in result.stderr
    assert data_file.read_bytes() == b"\xff\xfe"


def test_data_file_is_a_folder_gives_clear_error(tmp_path):
    # F2: courses.json is a directory
    (tmp_path / "courses.json").mkdir()
    result = run_cli(tmp_path, "gpa")
    assert result.returncode == 2
    assert "cannot be read" in result.stdout
    assert "Traceback" not in result.stderr


def test_failed_save_keeps_the_old_file(tmp_path, monkeypatch):
    # F3: a crash while writing must not empty the existing file
    data_file = tmp_path / "courses.json"
    original = '[{"name": "Calculus", "credits": 5, "percent": 96}]'
    data_file.write_text(original)

    def failing_dump(*args, **kwargs):
        raise OSError("simulated disk full")

    monkeypatch.setattr(gpa.json, "dump", failing_dump)
    with pytest.raises(OSError):
        gpa.save_courses([{"name": "X", "credits": 1, "percent": 1}], path=str(data_file))
    assert data_file.read_text() == original
    assert [p.name for p in tmp_path.iterdir()] == ["courses.json"]  # no temp file left behind


@pytest.mark.parametrize("name", ["Math\nGPA (KBTU 4.0 scale): 4.0", "Math\x1b[2J", "Tab\tName"])
def test_name_with_control_characters_is_rejected(tmp_path, name):
    # F5: no fake output lines or terminal escape codes
    result = run_cli(tmp_path, "add", name, "3", "90")
    assert result.returncode == 2
    assert "course name must be 1-40 characters" in result.stdout
    assert not (tmp_path / "courses.json").exists()


def test_kazakh_course_name_is_still_accepted(tmp_path, monkeypatch):
    # Found by human testing on Windows: output in cp1251 could not print "Қ" (UnicodeEncodeError).
    monkeypatch.setenv("PYTHONIOENCODING", "cp1251")
    result = subprocess.run([sys.executable, GPA_SCRIPT, "add", "Қазақ тілі", "3", "90"], cwd=tmp_path,
                            capture_output=True, check=False)
    assert result.returncode == 0, result.stderr.decode("utf-8", "replace")
    assert "Added Қазақ тілі" in result.stdout.decode("utf-8")
    assert json.loads((tmp_path / "courses.json").read_text(encoding="utf-8"))[0]["name"] == "Қазақ тілі"
