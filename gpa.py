"""GPA Calculator - simple command line tool for students.

Stores courses in a JSON file and calculates GPA on different scales.
"""

import argparse
import io
import json
import os
import sys
import tempfile

DATA_FILE = "courses.json"
NO_COURSES_MESSAGE = "No courses yet. Add one: python gpa.py add <name> <credits> <percent>"


class GradingScale:
    """One grading scale (Strategy). Every scale answers the same two questions:
    which letter does a percent get, and how many points is a letter worth."""

    def __init__(self, label: str, bands: list[tuple[float, str, float]]) -> None:
        # bands: (minimum percent, letter, points), from highest to lowest
        self.label = label
        self.bands = bands

    def percent_to_letter(self, percent: float) -> str:
        for minimum, letter, _points in self.bands:
            if percent >= minimum:
                return letter
        return self.bands[-1][1]

    def letter_to_points(self, letter: str) -> float:
        for _minimum, band_letter, points in self.bands:
            if band_letter == letter:
                return points
        raise KeyError(letter)


KBTU = GradingScale("KBTU 4.0 scale", [
    (95, "A", 4.0), (90, "A-", 3.67), (85, "B+", 3.33), (80, "B", 3.0),
    (75, "B-", 2.67), (70, "C+", 2.33), (65, "C", 2.0), (60, "C-", 1.67),
    (55, "D+", 1.33), (50, "D", 1.0), (0, "F", 0.0),
])

US = GradingScale("US 4.0 scale", [
    (90, "A", 4.0), (80, "B", 3.0), (70, "C", 2.0), (60, "D", 1.0), (0, "F", 0.0),
])

SCALES = {"kbtu": KBTU, "us": US}


def get_scale(name: str) -> GradingScale:
    if name not in SCALES:
        raise ValueError("Unknown scale: " + name)
    return SCALES[name]


def percent_to_letter(percent, scale):
    return get_scale(scale).percent_to_letter(percent)


def letter_to_points(letter, scale):
    return get_scale(scale).letter_to_points(letter)


MAX_CREDITS = 30
MAX_NAME_LENGTH = 40


# --- Input validation -------------------------------------------------------

def validate_course(credits: int, percent: float) -> None:
    """Reject values that would make the GPA meaningless (risk R1)."""
    if credits < 1 or credits > MAX_CREDITS:
        raise ValueError(f"credits must be between 1 and {MAX_CREDITS}, got {credits}")
    if percent < 0 or percent > 100:
        raise ValueError(f"percent must be between 0 and 100, got {percent}")


class CourseInputError(ValueError):
    """Raw input for a new course is invalid. `code` is the contract reason code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def parse_course_input(name: str, credits_text: str, percent_text: str) -> tuple[str, int, float]:
    """Turn raw text (from the command line or a form) into clean course values."""
    clean_name = name.strip()
    if not 1 <= len(clean_name) <= MAX_NAME_LENGTH or not clean_name.isprintable():
        raise CourseInputError("INVALID_NAME", f"course name must be 1-{MAX_NAME_LENGTH} characters")
    try:
        credits = int(credits_text.strip())
    except ValueError:
        credits = 0
    if not 1 <= credits <= MAX_CREDITS:
        raise CourseInputError("INVALID_CREDITS",
                               f"credits must be between 1 and {MAX_CREDITS} (whole number), got {credits_text}")
    try:
        percent = float(percent_text.strip())
    except ValueError:
        percent = -1.0
    if not 0 <= percent <= 100:
        raise CourseInputError("INVALID_PERCENT",
                               f"percent must be a number between 0 and 100, got {percent_text}")
    return clean_name, credits, percent


# --- Core logic --------------------------------------------------------------

def same_course(a: str, b: str) -> bool:
    return a.strip().casefold() == b.strip().casefold()


def add_course(courses: list[dict], name: str, credits_text: str, percent_text: str) -> tuple[str, str, list[dict]]:
    """Feature 'add a course'. Returns (reason code, message, new course list).
    The list that is passed in is never changed."""
    try:
        clean_name, credits, percent = parse_course_input(name, credits_text, percent_text)
    except CourseInputError as error:
        return error.code, "Error: " + str(error), courses
    if any(same_course(c["name"], clean_name) for c in courses):
        return "DUPLICATE_COURSE", "Error: course already added: " + clean_name, courses
    updated = courses + [{"name": clean_name, "credits": credits, "percent": percent}]
    return "ADDED", "Added " + clean_name, updated


def calculate_gpa(courses, scale):
    if not courses:
        raise ValueError("no courses to calculate GPA")
    total_points = 0
    total_credits = 0
    for course in courses:
        validate_course(course["credits"], course["percent"])
        letter = percent_to_letter(course["percent"], scale)
        points = letter_to_points(letter, scale)
        total_points += points * course["credits"]
        total_credits += course["credits"]
    return total_points / total_credits


class DataFileError(Exception):
    """courses.json exists but cannot be read as a list of courses (risk R2)."""


def check_course_record(item: object, index: int, path: str) -> None:
    """Every stored course must look like one written by `add` (review finding F1)."""
    ok = (isinstance(item, dict)
          and isinstance(item.get("name"), str)
          and isinstance(item.get("credits"), int) and not isinstance(item.get("credits"), bool)
          and isinstance(item.get("percent"), (int, float)) and not isinstance(item.get("percent"), bool))
    if ok:
        try:
            validate_course(item["credits"], item["percent"])  # type: ignore[index]
        except ValueError:
            ok = False
    if not ok:
        raise DataFileError(f"{path}: course #{index + 1} is not a valid course "
                            "(needs name, credits 1-30, percent 0-100); the file was not changed.")


def load_courses(path=DATA_FILE):
    if not os.path.exists(path):
        return []
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as error:
        raise DataFileError(f"{path} is not valid JSON ({error.msg}, line {error.lineno}). "
                            "Fix or rename the file; it was not changed.") from error
    except (UnicodeDecodeError, OSError) as error:  # review finding F2
        raise DataFileError(f"{path} cannot be read ({type(error).__name__}); it was not changed.") from error
    if not isinstance(data, list):
        raise DataFileError(f"{path} must contain a list of courses; it was not changed.")
    for index, item in enumerate(data):
        check_course_record(item, index, path)
    return data


def save_courses(courses, path=DATA_FILE):
    """Write to a temporary file first, then replace the old file in one step,
    so a failed write never leaves an empty or half-written file (review finding F3)."""
    folder = os.path.dirname(os.path.abspath(path))
    handle, temp_path = tempfile.mkstemp(prefix=".courses-", suffix=".tmp", dir=folder)
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as f:
            json.dump(courses, f, indent=2)
        os.replace(temp_path, path)
    except BaseException:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise


# --- User-facing output (CLI) ----------------------------------------------

def use_utf8_output() -> None:
    """Windows uses cp1251 when output is piped or redirected, and that code page has no
    Kazakh letters like "Қ". Print UTF-8 instead of crashing (found by human testing on Windows)."""
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8", errors="replace")


def main():
    use_utf8_output()
    parser = argparse.ArgumentParser(description="Simple GPA calculator")
    sub = parser.add_subparsers(dest="command")

    add = sub.add_parser("add", help="add a course")
    add.add_argument("name")
    add.add_argument("credits")
    add.add_argument("percent")

    sub.add_parser("list", help="list courses")

    gpa_cmd = sub.add_parser("gpa", help="show GPA")
    gpa_cmd.add_argument("--scale", default="kbtu", choices=sorted(SCALES))

    args = parser.parse_args()

    try:
        return run_command(args, parser)
    except DataFileError as error:
        print("Error: " + str(error))
        return 2


def run_command(args, parser):
    if args.command == "add":
        code, message, courses = add_course(load_courses(), args.name, args.credits, args.percent)
        if code != "ADDED":
            print(message)
            return 2
        new_gpa = calculate_gpa(courses, "kbtu")  # calculated before saving (review finding F4)
        save_courses(courses)
        print(message)
        print("GPA (" + KBTU.label + "): " + str(round(new_gpa, 2)))
    elif args.command == "list":
        courses = load_courses()
        if not courses:
            print(NO_COURSES_MESSAGE)
        for c in courses:
            print(c["name"] + " - " + str(c["credits"]) + " credits - " + str(c["percent"]) + "%")
    elif args.command == "gpa":
        courses = load_courses()
        if not courses:
            print(NO_COURSES_MESSAGE)
            return 0
        try:
            gpa = calculate_gpa(courses, args.scale)
        except ValueError as error:
            print("Error: " + str(error))
            return 2
        print("GPA (" + get_scale(args.scale).label + "): " + str(round(gpa, 2)))
    else:
        parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
