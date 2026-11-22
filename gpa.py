"""GPA Calculator - simple command line tool for students.

Stores courses in a JSON file and calculates GPA on different scales.
"""

import argparse
import json
import os

DATA_FILE = "courses.json"


def percent_to_letter(percent, scale):
    if scale == "kbtu":
        if percent >= 95:
            return "A"
        elif percent >= 90:
            return "A-"
        elif percent >= 85:
            return "B+"
        elif percent >= 80:
            return "B"
        elif percent >= 75:
            return "B-"
        elif percent >= 70:
            return "C+"
        elif percent >= 65:
            return "C"
        elif percent >= 60:
            return "C-"
        elif percent >= 55:
            return "D+"
        elif percent >= 50:
            return "D"
        else:
            return "F"
    elif scale == "us":
        if percent >= 90:
            return "A"
        elif percent >= 80:
            return "B"
        elif percent >= 70:
            return "C"
        elif percent >= 60:
            return "D"
        else:
            return "F"
    else:
        raise ValueError("Unknown scale: " + scale)


def letter_to_points(letter, scale):
    if scale == "kbtu":
        points = {
            "A": 4.0, "A-": 3.67, "B+": 3.33, "B": 3.0, "B-": 2.67,
            "C+": 2.33, "C": 2.0, "C-": 1.67, "D+": 1.33, "D": 1.0, "F": 0.0,
        }
        return points[letter]
    elif scale == "us":
        points = {"A": 4.0, "B": 3.0, "C": 2.0, "D": 1.0, "F": 0.0}
        return points[letter]
    else:
        raise ValueError("Unknown scale: " + scale)


def calculate_gpa(courses, scale):
    total_points = 0
    total_credits = 0
    for course in courses:
        letter = percent_to_letter(course["percent"], scale)
        points = letter_to_points(letter, scale)
        total_points += points * course["credits"]
        total_credits += course["credits"]
    return total_points / total_credits


def load_courses(path=DATA_FILE):
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return json.load(f)


def save_courses(courses, path=DATA_FILE):
    with open(path, "w") as f:
        json.dump(courses, f, indent=2)


def main():
    parser = argparse.ArgumentParser(description="Simple GPA calculator")
    sub = parser.add_subparsers(dest="command")

    add = sub.add_parser("add", help="add a course")
    add.add_argument("name")
    add.add_argument("credits", type=int)
    add.add_argument("percent", type=float)

    sub.add_parser("list", help="list courses")

    gpa_cmd = sub.add_parser("gpa", help="show GPA")
    gpa_cmd.add_argument("--scale", default="kbtu")

    args = parser.parse_args()

    if args.command == "add":
        courses = load_courses()
        courses.append({"name": args.name, "credits": args.credits, "percent": args.percent})
        save_courses(courses)
        print("Added " + args.name)
    elif args.command == "list":
        courses = load_courses()
        for c in courses:
            print(c["name"] + " - " + str(c["credits"]) + " credits - " + str(c["percent"]) + "%")
    elif args.command == "gpa":
        courses = load_courses()
        gpa = calculate_gpa(courses, args.scale)
        if args.scale == "kbtu":
            print("GPA (KBTU 4.0 scale): " + str(round(gpa, 2)))
        elif args.scale == "us":
            print("GPA (US 4.0 scale): " + str(round(gpa, 2)))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
