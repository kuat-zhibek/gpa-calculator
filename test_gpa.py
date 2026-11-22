from gpa import calculate_gpa, letter_to_points, percent_to_letter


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
