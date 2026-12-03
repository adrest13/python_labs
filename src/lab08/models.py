from datetime import date

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def validate_student(rec: dict, *, today: str | None = None) -> None:
    """Проверка корректности записи о студенте."""

    if not isinstance(rec, dict):
        raise ValueError("Запись студента должна быть словарем")

    if set(rec) != set(STUDENT_FIELDS):
        raise ValueError("Неверный набор ключей.")

    # Проверяем ФИО и группу
    for field in ("fio", "group"):
        if not isinstance(rec[field], str) or rec[field].strip() == "":
            raise ValueError(
                f"Поле '{field}' должно быть непустой строкой"
            )

    # Проверяем дату рождения
    birthdate = rec["birthdate"]

    if not isinstance(birthdate, str):
        raise ValueError(
            "Поле 'birthdate' должно быть строкой формата YYYY-MM-DD"
        )

    if len(birthdate) != 10 or birthdate[4] != "-" or birthdate[7] != "-":
        raise ValueError(
            "Поле 'birthdate' должно соответствовать формату YYYY-MM-DD"
        )

    try:
        birthday = date.fromisoformat(birthdate)
    except ValueError:
        raise ValueError(
            f"Некорректная или несуществующая дата рождения: '{birthdate}'"
        )

    current_date = date.today()

    if today is not None:
        try:
            current_date = date.fromisoformat(today)
        except (ValueError, TypeError):
            raise ValueError(
                f"Некорректная или несуществующая дата референса: '{today}'"
            )

    if birthday > current_date:
        raise ValueError("Дата рождения ещё не наступила")

    # Проверяем средний балл
    score = rec["gpa"]

    if not isinstance(score, (int, float)) or isinstance(score, bool):
        raise ValueError("Поле 'gpa' должно быть int или float")

    if not 0 <= score <= 5:
        raise ValueError(
            f"Поле 'gpa' должно быть в диапазоне от 0 до 5, получено: {score}"
        )


def make_student(fio: str, birthdate: str, group: str, gpa: float | int) -> dict:
    """Создание словаря с информацией о студенте."""

    student = dict(
        fio=fio,
        birthdate=birthdate,
        group=group,
        gpa=gpa
    )

    validate_student(student)

    student["fio"] = student["fio"].strip()
    student["group"] = student["group"].strip()
    student["gpa"] = float(student["gpa"])

    return student


def student_age(rec: dict, today: date | None = None) -> int:
    """Определение возраста студента в полных годах."""

    validate_student(rec)

    birthday = date.fromisoformat(rec["birthdate"])

    if today is None:
        today = date.today()

    elif isinstance(today, str):
        try:
            today = date.fromisoformat(today)
        except ValueError:
            raise ValueError(
                f"Некорректная или несуществующая дата референса: '{today}'"
            )

    if birthday > today:
        raise ValueError("Дата рождения ещё не наступила")

    age = today.year - birthday.year

    if (today.month, today.day) < (birthday.month, birthday.day):
        age -= 1

    return age


def _age_word(age: int) -> str:
    """Выбор правильного окончания для возраста."""

    last_digit = age % 10
    last_two = age % 100

    if 11 <= last_two <= 14:
        return "лет"

    if last_digit == 1:
        return "год"

    if 2 <= last_digit <= 4:
        return "года"

    return "лет"


def format_student(rec: dict) -> str:
    """Представление информации о студенте в виде строки."""

    age = student_age(rec)

    names = rec["fio"].split()
    surname = names[0].capitalize()

    initials = ""

    for name in names[1:]:
        initials += name[0].upper() + "."

    if initials:
        surname += " " + initials

    group = rec["group"].strip().upper()
    score = rec["gpa"]
    age_word = _age_word(age)

    return f"{surname} ({group}), {age} {age_word}, GPA {score:.2f}"


def student_to_dict(rec: dict) -> dict:
    """Создание нормализованной копии записи студента."""

    validate_student(rec)

    result = rec.copy()

    result["fio"] = result["fio"].strip()
    result["group"] = result["group"].strip()
    result["gpa"] = float(result["gpa"])

    return result


def student_from_dict(d: dict) -> dict:
    """Создание записи студента из входного словаря."""

    if not isinstance(d, dict):
        raise ValueError("Входные данные должны быть словарем")

    missing = []

    for field in STUDENT_FIELDS:
        if field not in d:
            missing.append(field)

    if missing:
        raise ValueError(
            f"В словаре отсутствуют обязательные поля: {missing}"
        )

    return make_student(
        d["fio"],
        d["birthdate"],
        d["group"],
        d["gpa"]
    )


def update_student(rec: dict, **fields) -> dict:
    """Обновление данных студента без изменения исходной записи."""

    validate_student(rec)

    for field in fields:
        if field not in STUDENT_FIELDS:
            raise KeyError(
                f"Неизвестное поле записи Student: '{field}'"
            )

    result = rec.copy()
    result.update(fields)

    return student_from_dict(result)