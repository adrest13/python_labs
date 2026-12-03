import json
import csv
from pathlib import Path

from src.lab08.models import (
    STUDENT_FIELDS,
    student_from_dict,
    student_to_dict
)
from src.lab04.io_txt_csv import ensure_parent_dir


def students_to_json(students: list[dict], path: str | Path) -> None:
    """Сохранение списка студентов в JSON-файл."""

    if not isinstance(students, (list, tuple)):
        raise ValueError("Ожидался список записей студентов")

    records = []

    for number, rec in enumerate(students, start=1):
        try:
            converted = student_to_dict(rec)
        except ValueError as error:
            raise ValueError(
                f"Ошибка при записи №{number}: {error}"
            ) from error

        records.append(converted)

    ensure_parent_dir(path)

    content = json.dumps(records, ensure_ascii=False, indent=2)
    Path(path).write_text(content, encoding="utf-8")


def students_from_json(path: str | Path) -> list[dict]:
    """Чтение и проверка записей студентов из JSON."""

    content = Path(path).read_text(encoding="utf-8")
    records = json.loads(content)

    if not isinstance(records, list):
        raise ValueError("JSON должен быть списком")

    result = []

    for number, rec in enumerate(records, start=1):
        try:
            student = student_from_dict(rec)
        except ValueError as error:
            raise ValueError(
                f"Ошибка при записи №{number}: {error}"
            ) from error

        result.append(student)

    return result


def students_from_csv(path: str | Path) -> list[dict]:
    """Загрузка студентов из CSV-файла."""

    result = []

    with Path(path).open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        headers = reader.fieldnames

        if headers is None:
            return result

        if set(headers) != set(STUDENT_FIELDS):
            raise ValueError(
                f"Неверный заголовок CSV: {headers}. "
                f"Ожидалось: {list(STUDENT_FIELDS)}"
            )

        for number, record in enumerate(reader, start=2):

            if None in record:
                raise ValueError(
                    f"Строка {number}: лишние столбцы в CSV"
                )

            score = record.get("gpa")

            if score is None or score.strip() == "":
                raise ValueError(
                    f"Строка {number}: отсутствует значение 'gpa'"
                )

            try:
                score = float(score)
            except ValueError:
                raise ValueError(
                    f"Строка {number}: 'gpa' должно быть числом"
                )

            record["gpa"] = score

            try:
                student = student_from_dict(record)
            except ValueError as error:
                raise ValueError(
                    f"Строка {number}: {error}"
                ) from error

            result.append(student)

    return result