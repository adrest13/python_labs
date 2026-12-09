import argparse
import sys

from src.lab08.models import make_student, format_student

from src.lab09.group import (
    add_student,
    list_students,
    find_students,
    remove_student,
    update_student,
    stats
)


def main():
    parser = argparse.ArgumentParser(
        description="База данных студентов"
    )

    parser.add_argument(
        "--db",
        default="data/lab09/students.csv"
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True
    )

    # Добавление студента
    add = commands.add_parser("add")
    add.add_argument("--fio", required=True)
    add.add_argument("--birthdate", required=True)
    add.add_argument("--group", required=True)
    add.add_argument("--gpa", required=True)

    # Вывод списка
    show = commands.add_parser("list")
    show.add_argument("--sort", choices=["fio", "gpa"])

    # Поиск студента
    find = commands.add_parser("find")
    find.add_argument("--q", required=True)

    # Удаление студента
    remove = commands.add_parser("remove")
    remove.add_argument("--fio", required=True)

    # Изменение данных студента
    update = commands.add_parser("update")
    update.add_argument("--fio", required=True)
    update.add_argument("--birthdate")
    update.add_argument("--group")
    update.add_argument("--gpa")

    # Статистика
    commands.add_parser("stats")

    args = parser.parse_args()
    path = args.db

    try:
        if args.command == "add":
            student = make_student(
                args.fio,
                args.birthdate,
                args.group,
                float(args.gpa)
            )

            add_student(path, student)
            print("Студент успешно добавлен")

        elif args.command == "list":
            students = list_students(path, args.sort)

            if not students:
                print("База данных пуста")

            for student in students:
                print(format_student(student))

        elif args.command == "find":
            students = find_students(path, args.q)

            if not students:
                print("Студенты не найдены")

            for student in students:
                print(format_student(student))

        elif args.command == "remove":
            count = remove_student(path, args.fio)
            print(f"Удалено записей: {count}")

        elif args.command == "update":
            fields = {}

            for key in ("birthdate", "group", "gpa"):
                value = getattr(args, key)

                if value is not None:
                    fields[key] = value

            if "gpa" in fields:
                fields["gpa"] = float(fields["gpa"])

            if not fields:
                raise ValueError("Не указаны поля для изменения")

            if update_student(path, args.fio, **fields):
                print("Данные студента обновлены")
            else:
                print("Студент не найден")

        elif args.command == "stats":
            info = stats(path)

            print(f"Количество студентов: {info['count']}")

            if info["count"] > 0:
                print(f"Минимальный GPA: {info['min_gpa']:.2f}")
                print(f"Максимальный GPA: {info['max_gpa']:.2f}")
                print(f"Средний GPA: {info['avg_gpa']:.2f}")

                print("\nКоличество студентов по группам:")

                for group, count in info["groups"].items():
                    print(f"{group}: {count}")

                print("\nТоп-5 студентов:")

                for i, student in enumerate(
                    info["top_5_students"], start=1
                ):
                    print(f"{i}. {student['fio']} — {student['gpa']:.2f}")

    except (ValueError, KeyError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())