#Jason Wacker
#CIS261
#WK10 VIBE Coding

import math
import os
import sys


DATA_FILE = "student_grades.txt"


def calculate_average(scores):
    return sum(scores) / len(scores)


def calculate_grade(average):
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


class Student:
    def __init__(self, name, student_id, test1, test2, test3):
        self.name = name
        self.id = student_id
        self.test_scores = [float(test1), float(test2), float(test3)]
        self.average = calculate_average(self.test_scores)
        self.grade = calculate_grade(self.average)


def get_test_score(test_number):
    while True:
        score_text = input(f"Enter test score {test_number} (0-100): ").strip()
        try:
            score = float(score_text)
        except ValueError:
            print("Please enter a valid number.")
            continue

        if math.isfinite(score) and 0 <= score <= 100:
            return score
        print("Test scores must be between 0 and 100.")


def add_student(students):
    name = input("Enter student name: ").strip()
    student_id = input("Enter student ID: ").strip()

    if not name or not student_id:
        print("Name and ID cannot be blank.")
        return
    if "|" in name or "|" in student_id or "\n" in name or "\n" in student_id:
        print("Name and ID cannot contain a pipe or newline character.")
        return
    if any(student.id == student_id for student in students):
        print("That student ID already exists.")
        return

    scores = [get_test_score(number) for number in range(1, 4)]
    students.append(Student(name, student_id, *scores))
    print("Student record added.")


def view_student_record(students):
    student_id = input("Enter the student ID to view: ").strip()
    for student in students:
        if student.id == student_id:
            display_students([student])
            return
    print("Student not found.")


def display_students(students):
    if not students:
        print("No student records found.")
        return

    headers = ["Name", "ID", "Test 1", "Test 2", "Test 3", "Average", "Grade"]
    rows = [
        [
            student.name,
            student.id,
            *(f"{score:.2f}" for score in student.test_scores),
            f"{student.average:.2f}",
            student.grade,
        ]
        for student in students
    ]
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in rows))
        for index in range(len(headers))
    ]

    def format_row(values):
        return "| " + " | ".join(
            value.ljust(widths[index]) for index, value in enumerate(values)
        ) + " |"

    print(format_row(headers))
    print("|-" + "-|-".join("-" * width for width in widths) + "-|")
    for row in rows:
        print(format_row(row))


def display_class_statistics(students):
    if not students:
        print("Class statistics are unavailable because there are no student records.")
        return

    print("=" * 60)
    print("CLASS STATISTICS")
    print("=" * 60)

    averages = [student.average for student in students]
    highest_average = max(averages)
    lowest_average = min(averages)
    highest_names = ", ".join(
        student.name for student in students if student.average == highest_average
    )
    lowest_names = ", ".join(
        student.name for student in students if student.average == lowest_average
    )
    print(f"Highest Average: {highest_average:.2f} ({highest_names})")
    print(f"Lowest Average: {lowest_average:.2f} ({lowest_names})")
    print(f"Class Average: {calculate_average(averages):.2f}")
    print("Grade Distribution")
    for grade in ("A", "B", "C", "D", "F"):
        count = sum(student.grade == grade for student in students)
        if count:
            print(f"  {grade}: {count} student(s)")


def search_student(students):
    search_name = input("Enter the student name to search for: ").strip().casefold()
    matches = [
        student for student in students
        if search_name in student.name.casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print("No students found with that name.")


def load_students(filename=DATA_FILE):
    students = []
    try:
        with open(filename, "r", encoding="utf-8") as student_file:
            for line_number, line in enumerate(student_file, start=1):
                fields = line.rstrip("\n").split("|")
                try:
                    if len(fields) != 7:
                        raise ValueError("expected seven pipe-delimited fields")
                    name, student_id = fields[:2]
                    scores = [float(value) for value in fields[2:5]]
                    if not name or not student_id:
                        raise ValueError("name and ID cannot be blank")
                    if not all(math.isfinite(score) and 0 <= score <= 100 for score in scores):
                        raise ValueError("test scores must be between 0 and 100")
                    if any(student.id == student_id for student in students):
                        raise ValueError("duplicate student ID")
                    students.append(Student(name, student_id, *scores))
                except ValueError as error:
                    print(f"Skipping invalid record on line {line_number}: {error}.")
    except FileNotFoundError:
        print("No saved records found. Starting with an empty student list.")
    except OSError as error:
        print(f"Could not load student records from {filename}: {error}")
    else:
        print(f"Loaded {len(students)} student record(s) from {filename}.")
    return students


def save_students(students, filename=DATA_FILE):
    try:
        with open(filename, "w", encoding="utf-8") as student_file:
            for student in students:
                scores = "|".join(f"{score:.2f}" for score in student.test_scores)
                student_file.write(
                    f"{student.name}|{student.id}|{scores}|"
                    f"{student.average:.2f}|{student.grade}\n"
                )
    except OSError as error:
        print(f"Could not save student records to {filename}: {error}")
        return False

    print(f"Saved {len(students)} student record(s) to {filename}.")
    return True


def read_menu_choice():
    print("Choose an option (press ESC to exit): ", end="", flush=True)
    if not sys.stdin.isatty():
        try:
            return input().strip()
        except EOFError:
            return "\x1b"

    if os.name == "nt":
        import msvcrt

        key = msvcrt.getwch()
        if key in ("\x00", "\xe0"):
            msvcrt.getwch()
            return ""
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            key = os.read(file_descriptor, 1).decode(errors="ignore")
            if key == "\x1b":
                import select
                # Arrow/function keys send ESC plus more bytes; a real ESC press sends only ESC.
                if select.select([file_descriptor], [], [], 0.05)[0]:
                    os.read(file_descriptor, 32)
                    return ""
        finally:
            termios.tcsetattr(
                file_descriptor, termios.TCSADRAIN, previous_settings
            )

    print("ESC" if key == "\x1b" else key)
    return key.strip()


def main():
    students = load_students()
    menu = (
        "\nStudent Records Menu\n"
        "1. Add student\n"
        "2. View student record\n"
        "3. Display all students\n"
        "4. Class statistics\n"
        "5. Search student by name\n"
        "6. Save records"
    )

    while True:
        print(menu)
        choice = read_menu_choice()
        if choice == "\x1b":
            save_students(students)
            print("Goodbye.")
            break
        if choice == "1":
            add_student(students)
        elif choice == "2":
            view_student_record(students)
        elif choice == "3":
            display_students(students)
        elif choice == "4":
            display_class_statistics(students)
        elif choice == "5":
            search_student(students)
        elif choice == "6":
            save_students(students)
        else:
            print("Please choose a number from 1 to 6, or press ESC to exit.")


if __name__ == "__main__":
    main()
