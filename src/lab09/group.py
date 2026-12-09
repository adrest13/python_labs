import csv
from pathlib import Path
from src.lab08.models import (
    STUDENT_FIELDS,
    validate_student,
    student_from_dict
)


def ensure_storage(path):
    path = Path(path)

    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(STUDENT_FIELDS)


def load_students(path):
    students = []

    with open(path, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames != list(STUDENT_FIELDS):
            raise ValueError("Некорректный заголовок CSV")

        for row in reader:
            if None in row or None in row.values():
                raise ValueError("Некорректное количество столбцов")

            try:
                row["gpa"] = float(row["gpa"])
            except (ValueError, TypeError):
                raise ValueError("GPA должен быть числом")

            student = student_from_dict(row)
            students.append(student)

    return students


def save_students(path, students):
    for student in students:
        validate_student(student)

    ensure_storage(path)

    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=STUDENT_FIELDS)
        writer.writeheader()
        writer.writerows(students)


def add_student(path, student):
    validate_student(student)

    ensure_storage(path)
    students = load_students(path)

    for existing in students:
        if existing["fio"] == student["fio"]:
            raise ValueError("Студент с таким ФИО уже существует")

    students.append(student)
    save_students(path, students)


def list_students(path, sort_by=None):
    if sort_by not in (None, "fio", "gpa"):
        raise ValueError("Неизвестный параметр сортировки")

    students = load_students(path)

    if sort_by is None:
        return students

    return sorted(students, key=lambda student: student[sort_by])


def find_students(path, substr):
    students = load_students(path)
    result = []

    for student in students:
        if substr.casefold() in student["fio"].casefold():
            result.append(student)

    return result


def remove_student(path, fio):
    students = load_students(path)
    remaining = []

    for student in students:
        if student["fio"] != fio:
            remaining.append(student)

    removed = len(students) - len(remaining)

    if removed > 0:
        save_students(path, remaining)

    return removed


def update_student(path, fio, **fields):
    for key in fields:
        if key not in STUDENT_FIELDS:
            raise KeyError(f"Неизвестное поле: {key}")

    students = load_students(path)

    for i in range(len(students)):
        if students[i]["fio"] == fio:
            updated = students[i].copy()
            updated.update(fields)

            validate_student(updated)

            students[i] = updated
            save_students(path, students)

            return True

    return False


def stats(path):
    students = load_students(path)

    result = {
        "count": len(students),
        "min_gpa": None,
        "max_gpa": None,
        "avg_gpa": None,
        "groups": {},
        "top_5_students": []
    }

    if not students:
        return result

    grades = []

    for student in students:
        grades.append(student["gpa"])

        group = student["group"]

        if group not in result["groups"]:
            result["groups"][group] = 0

        result["groups"][group] += 1

    result["min_gpa"] = min(grades)
    result["max_gpa"] = max(grades)
    result["avg_gpa"] = sum(grades) / len(grades)

    top = sorted(
        students,
        key=lambda student: student["gpa"],
        reverse=True
    )[:5]

    for student in top:
        result["top_5_students"].append({
            "fio": student["fio"],
            "gpa": student["gpa"]
        })

    return result