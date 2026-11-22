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
