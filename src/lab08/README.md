## ЛР8 — Модель данных Student, валидация и сериализация

## Задание A - реализация `models.py`

### Модель данных студента

В качестве модели используется обычный словарь Python. Для каждой записи определены четыре обязательных поля:

```python
STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")
```

| Поле | Тип данных | Описание |
| --- | --- | --- |
| `fio` | `str` | ФИО студента |
| `birthdate` | `str` | Дата рождения в формате YYYY-MM-DD |
| `group` | `str` | Учебная группа |
| `gpa` | `int` / `float` | Средний балл от 0 до 5 включительно |

### Функция `validate_student`

Проверяет тип записи, точное совпадение набора ключей с `STUDENT_FIELDS` и корректность каждого значения. При успешной проверке возвращает `None`, иначе вызывает `ValueError` с объяснением причины ошибки.

- ФИО и группа должны быть строками, содержащими хотя бы один непробельный символ.
- Дата рождения должна иметь формат `YYYY-MM-DD`, существовать в календаре и не превышать текущую или переданную референсную дату `today`.
- Средний балл должен быть числом от 0 до 5. Значения `True` и `False` не принимаются, несмотря на то что `bool` является подклассом `int`.

### Функция `make_student`

Создаёт словарь, проверяет его через `validate_student`, убирает пробелы по краям ФИО и группы, после чего приводит GPA к типу `float`.

```python
def make_student(fio: str, birthdate: str, group: str, gpa: float | int) -> dict:
    student = dict(fio=fio, birthdate=birthdate, group=group, gpa=gpa)
    validate_student(student)

    student["fio"] = student["fio"].strip()
    student["group"] = student["group"].strip()
    student["gpa"] = float(student["gpa"])

    return student
```

Проверка корректной работы:

```python
from src.lab08.models import make_student, validate_student

student = make_student("  Соколов Алексей Олегович  ", "2007-09-15", "  идб-25-01  ", 4)
print(student)
print(validate_student(student))
```

Результат:

```text
{'fio': 'Соколов Алексей Олегович', 'birthdate': '2007-09-15', 'group': 'идб-25-01', 'gpa': 4.0}
None
```

### Функция `student_age`

Вычисляет возраст в полных годах. Если день рождения в текущем году ещё не наступил, из разницы годов вычитается единица. Аргумент `today` позволяет рассчитать возраст на определённую дату. Если аргумент не передан, используется `date.today()`.

Основная часть функции:

```python
age = today.year - birthday.year

if (today.month, today.day) < (birthday.month, birthday.day):
    age -= 1

return age
```

Проверка возраста до, во время и после дня рождения:

```python
from datetime import date
from src.lab08.models import make_student, student_age

student = make_student("Соколов Алексей Олегович", "2007-09-15", "ИДБ-25-01", 4.3)

print(student_age(student, date(2026, 9, 14)))
print(student_age(student, date(2026, 9, 15)))
print(student_age(student, "2026-09-16"))
```

Результат:

```text
18
19
19
```

### Функции `_age_word` и `format_student`

`_age_word` выбирает правильное склонение слова «год» по последним цифрам возраста, отдельно учитывая числа от 11 до 14 по остатку от деления на 100.

`format_student` получает возраст студента, сокращает имя и отчество до инициалов, переводит название группы в верхний регистр и выводит GPA с двумя знаками после точки.

```python
from src.lab08.models import make_student, format_student, _age_word

student = make_student("соколов алексей олегович", "2007-09-15", "идб-25-01", 4.3)
print(format_student(student))

for age in (21, 22, 25, 111):
    print(age, _age_word(age))
```

Пример результата на 04.12.2026 (возраст в первой строке зависит от даты запуска):

```text
Соколов А.О. (ИДБ-25-01), 19 лет, GPA 4.30
21 год
22 года
25 лет
111 лет
```

### Функции `student_to_dict` и `student_from_dict`

`student_to_dict` проверяет запись и создаёт её копию с нормализованными значениями. Исходный словарь не меняется.

`student_from_dict` проверяет тип входных данных и наличие обязательных полей, затем вызывает `make_student`. Дополнительные поля при десериализации игнорируются. Это отличается от прямого вызова `validate_student`, который требует точного набора ключей.

```python
from src.lab08.models import student_from_dict, student_to_dict

raw = {
    "fio": "  Соколов Алексей Олегович  ",
    "birthdate": "2007-09-15",
    "group": "  ИДБ-25-01  ",
    "gpa": 4,
    "comment": "Дополнительное поле"
}

student = student_from_dict(raw)
copy_student = student_to_dict(student)

print(copy_student)
print(student == copy_student)
print(student is copy_student)
```

Результат:

```text
{'fio': 'Соколов Алексей Олегович', 'birthdate': '2007-09-15', 'group': 'ИДБ-25-01', 'gpa': 4.0}
True
False
```

### Функция `update_student` (дополнительное задание)

Принимает исходную запись и поля для изменения. Проверяет, что имена полей входят в `STUDENT_FIELDS`, копирует словарь методом `copy()` и обновляет его методом `update()`. Новая запись проходит повторную проверку при вызове `student_from_dict`.

```python
def update_student(rec: dict, **fields) -> dict:
    validate_student(rec)

    for field in fields:
        if field not in STUDENT_FIELDS:
            raise KeyError(f"Неизвестное поле записи Student: '{field}'")

    result = rec.copy()
    result.update(fields)

    return student_from_dict(result)
```

Проверка того, что исходная запись не изменяется:

```python
from src.lab08.models import make_student, update_student

student = make_student("Соколов Алексей Олегович", "2007-09-15", "ИДБ-25-01", 4.3)
updated = update_student(student, gpa=4.9, group="ИДБ-25-02")

print(student["group"], student["gpa"])
print(updated["group"], updated["gpa"])
print(student is updated)
```

Результат:

```text
ИДБ-25-01 4.3
ИДБ-25-02 4.9
False
```

### Проверка модели на некорректных данных

Для проверки ошибок используется `try/except`: это позволяет вывести сообщение исключения и перейти к следующему примеру, не завершая весь проверочный скрипт.

```python
from src.lab08.models import validate_student, make_student, student_age, student_from_dict, update_student

student = make_student("Соколов Алексей Олегович", "2007-09-15", "ИДБ-25-01", 4.3)

cases = [
    ("Не словарь", []),
    ("Не хватает ключа", {"fio": "Соколов Алексей"}),
    ("Лишний ключ", {**student, "city": "Москва"}),
    ("Пустое ФИО", {**student, "fio": "   "}),
    ("Группа не строка", {**student, "group": 101}),
    ("Дата не строка", {**student, "birthdate": 2007}),
    ("Неверный формат даты", {**student, "birthdate": "15.09.2007"}),
    ("Несуществующая дата", {**student, "birthdate": "2007-02-30"}),
    ("Дата из будущего", {**student, "birthdate": "2099-01-01"}),
    ("GPA строкой", {**student, "gpa": "4.3"}),
    ("GPA логического типа", {**student, "gpa": True}),
    ("GPA ниже нуля", {**student, "gpa": -1}),
    ("GPA выше пяти", {**student, "gpa": 6}),
]

for title, record in cases:
    try:
        validate_student(record, today="2026-12-04")
    except ValueError as error:
        print(f"{title}: {type(error).__name__}: {error}")

for score in (0, 5):
    print("Допустимый GPA:", update_student(student, gpa=score)["gpa"])
```

Результат:

```text
Не словарь: ValueError: Запись студента должна быть словарем
Не хватает ключа: ValueError: Неверный набор ключей.
Лишний ключ: ValueError: Неверный набор ключей.
Пустое ФИО: ValueError: Поле 'fio' должно быть непустой строкой
Группа не строка: ValueError: Поле 'group' должно быть непустой строкой
Дата не строка: ValueError: Поле 'birthdate' должно быть строкой формата YYYY-MM-DD
Неверный формат даты: ValueError: Поле 'birthdate' должно соответствовать формату YYYY-MM-DD
Несуществующая дата: ValueError: Некорректная или несуществующая дата рождения: '2007-02-30'
Дата из будущего: ValueError: Дата рождения ещё не наступила
GPA строкой: ValueError: Поле 'gpa' должно быть int или float
GPA логического типа: ValueError: Поле 'gpa' должно быть int или float
GPA ниже нуля: ValueError: Поле 'gpa' должно быть в диапазоне от 0 до 5, получено: -1
GPA выше пяти: ValueError: Поле 'gpa' должно быть в диапазоне от 0 до 5, получено: 6
Допустимый GPA: 0.0
Допустимый GPA: 5.0
```

Дополнительная проверка десериализации, возраста и обновления записи:

```python
from src.lab08.models import make_student, student_from_dict, student_age, update_student

student = make_student("Соколов Алексей Олегович", "2007-09-15", "ИДБ-25-01", 4.3)

checks = [
    lambda: student_from_dict({"fio": "Соколов Алексей"}),
    lambda: student_age(student, "2000-01-01"),
    lambda: student_age(student, "2026-02-30"),
    lambda: update_student(student, course=2),
    lambda: update_student(student, gpa=8),
]

for check in checks:
    try:
        check()
    except (ValueError, KeyError) as error:
        print(f"{type(error).__name__}: {error}")
```

Результат:

```text
ValueError: В словаре отсутствуют обязательные поля: ['birthdate', 'group', 'gpa']
ValueError: Дата рождения ещё не наступила
ValueError: Некорректная или несуществующая дата референса: '2026-02-30'
KeyError: "Неизвестное поле записи Student: 'course'"
ValueError: Поле 'gpa' должно быть в диапазоне от 0 до 5, получено: 8
```

## Задание B - реализация `serialize.py`

### Функция `students_to_json`

Принимает список или кортеж студентов. Каждая запись преобразуется в обычный словарь через `student_to_dict`. Только после успешной проверки всех записей создаётся родительская директория (при необходимости) и записывается файл.

Для сериализации используется `json.dumps()` с параметрами `ensure_ascii=False` и `indent=2`. Файл записывается методом `Path.write_text()` в кодировке UTF-8. Кириллица сохраняется в читаемом виде.

### Функция `students_from_json`

Читает содержимое файла методом `Path.read_text()` и преобразует JSON в объект Python через `json.loads()`. Проверяет, что корневой объект — список. Затем каждая запись передаётся в `student_from_dict`.

Проверка корректной записи и чтения JSON (запуск из корня проекта):

```python
from src.lab08.models import make_student
from src.lab08.serialize import students_to_json, students_from_json

students = [
    make_student("Соколов Алексей Олегович", "2007-09-15", "ИДБ-25-01", 4.3),
    make_student("Орлова Мария Денисовна", "2008-03-20", "ИДБ-25-02", 5),
]

path = "data/lab08/students_demo.json"
students_to_json(students, path)
loaded = students_from_json(path)

for student in loaded:
    print(student)

print(students == loaded)
```

Содержимое созданного файла `students_demo.json`:

```json
[
  {
    "fio": "Соколов Алексей Олегович",
    "birthdate": "2007-09-15",
    "group": "ИДБ-25-01",
    "gpa": 4.3
  },
  {
    "fio": "Орлова Мария Денисовна",
    "birthdate": "2008-03-20",
    "group": "ИДБ-25-02",
    "gpa": 5.0
  }
]
```

Результат в консоли:

```text
{'fio': 'Соколов Алексей Олегович', 'birthdate': '2007-09-15', 'group': 'ИДБ-25-01', 'gpa': 4.3}
{'fio': 'Орлова Мария Денисовна', 'birthdate': '2008-03-20', 'group': 'ИДБ-25-02', 'gpa': 5.0}
True
```

### Проверка чтения битых JSON-файлов

Используется политика `strict`: при первой некорректной записи функция завершает работу с исключением. Она не пропускает испорченные данные и не возвращает частично загруженный список. Номер записи указывается начиная с 1.

Для проверки создаются временные файлы с различными ошибками. Исходные файлы лабораторной не перезаписываются.

```python
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from src.lab08.models import make_student
from src.lab08.serialize import students_from_json

student = make_student("Соколов Алексей Олегович", "2007-09-15", "ИДБ-25-01", 4.3)

cases = {
    "bad_gpa": json.dumps([student, {**student, "gpa": 7}]),
    "missing_field": json.dumps([{"fio": "Соколов Алексей"}]),
    "bad_date": json.dumps([{**student, "birthdate": "2007-02-30"}]),
    "bad_record": json.dumps([123]),
    "not_list": json.dumps(student),
    "bad_syntax": "[",
    "empty_list": "[]",
}

with TemporaryDirectory() as directory:
    for name, content in cases.items():
        path = Path(directory) / f"{name}.json"
        path.write_text(content, encoding="utf-8")

        try:
            print(f"{name}: {students_from_json(path)}")
        except ValueError as error:
            print(f"{name}: {type(error).__name__}: {error}")

    try:
        students_from_json(Path(directory) / "missing.json")
    except FileNotFoundError as error:
        print(type(error).__name__)
```

Результат:

```text
bad_gpa: ValueError: Ошибка при записи №2: Поле 'gpa' должно быть в диапазоне от 0 до 5, получено: 7
missing_field: ValueError: Ошибка при записи №1: В словаре отсутствуют обязательные поля: ['birthdate', 'group', 'gpa']
bad_date: ValueError: Ошибка при записи №1: Некорректная или несуществующая дата рождения: '2007-02-30'
bad_record: ValueError: Ошибка при записи №1: Входные данные должны быть словарем
not_list: ValueError: JSON должен быть списком
bad_syntax: JSONDecodeError: Expecting value: line 1 column 2 (char 1)
empty_list: []
FileNotFoundError
```

`JSONDecodeError` — исключение библиотеки `json`, являющееся подклассом `ValueError`. Отсутствующий файл вызывает `FileNotFoundError`.

### Проверка записи некорректных данных в JSON

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from src.lab08.models import make_student
from src.lab08.serialize import students_to_json

student = make_student("Соколов Алексей Олегович", "2007-09-15", "ИДБ-25-01", 4.3)

with TemporaryDirectory() as directory:
    path = Path(directory) / "output.json"

    for records in (student, [student, {**student, "gpa": -2}]):
        try:
            students_to_json(records, path)
        except ValueError as error:
            print(f"{type(error).__name__}: {error}")

    print("Файл создан:", path.exists())
    students_to_json([], path)
    print(path.read_text(encoding="utf-8"))
```

Результат:

```text
ValueError: Ожидался список записей студентов
ValueError: Ошибка при записи №2: Поле 'gpa' должно быть в диапазоне от 0 до 5, получено: -2
Файл создан: False
[]
```

При наличии битой записи файл не открывается для записи, поскольку валидация выполняется раньше. Пустой список, напротив, является допустимым входным значением.

## Дополнительное задание - чтение CSV

### Функция `students_from_csv`

Открывает CSV-файл в кодировке UTF-8 и использует `csv.DictReader`. Проверяет набор полей заголовка, затем обрабатывает строки по очереди. Нумерация начинается с 2, так как первая строка содержит заголовок.

Ожидаемые столбцы: `fio,birthdate,group,gpa`. Порядок столбцов может отличаться, поскольку заголовок проверяется через множества.

При чтении все значения являются строками, поэтому GPA отдельно преобразуется в `float` перед передачей записи в `student_from_dict`.

Основная часть преобразования:

```python
score = record.get("gpa")

if score is None or score.strip() == "":
    raise ValueError(f"Строка {number}: отсутствует значение 'gpa'")

try:
    score = float(score)
except ValueError:
    raise ValueError(f"Строка {number}: 'gpa' должно быть числом")

record["gpa"] = score
```

### Проверка корректного CSV

Содержимое файла `data/lab08/students_demo.csv`:

```csv
fio,birthdate,group,gpa
Соколов Алексей Олегович,2007-09-15,ИДБ-25-01,4.3
Орлова Мария Денисовна,2008-03-20,ИДБ-25-02,5
```

Проверка:

```python
from src.lab08.serialize import students_from_csv

students = students_from_csv("data/lab08/students_demo.csv")
for student in students:
    print(student)
    print(type(student["gpa"]).__name__)
```

Результат:

```text
{'fio': 'Соколов Алексей Олегович', 'birthdate': '2007-09-15', 'group': 'ИДБ-25-01', 'gpa': 4.3}
float
{'fio': 'Орлова Мария Денисовна', 'birthdate': '2008-03-20', 'group': 'ИДБ-25-02', 'gpa': 5.0}
float
```

### Проверка битых CSV-файлов

При неверном заголовке, лишнем значении в строке, отсутствующем или нечисловом GPA и при нарушении ограничений модели чтение прекращается. Проверочный скрипт создаёт временные CSV с каждым видом ошибки.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from src.lab08.serialize import students_from_csv

header = "fio,birthdate,group,gpa\n"
row = "Соколов Алексей Олегович,2007-09-15,ИДБ-25-01,"

cases = {
    "bad_header": "fio,birthdate,group,score\n" + row + "4.3\n",
    "extra_column": header + row + "4.3,лишнее\n",
    "empty_gpa": header + row + "\n",
    "missing_gpa": header + row[:-1] + "\n",
    "text_gpa": header + row + "abc\n",
    "bad_gpa": header + row + "4.3\n" + row + "7\n",
    "bad_date": header + "Соколов Алексей,2007-02-30,ИДБ-25-01,4.3\n",
    "empty_file": "",
    "header_only": header,
}

with TemporaryDirectory() as directory:
    for name, content in cases.items():
        path = Path(directory) / f"{name}.csv"
        path.write_text(content, encoding="utf-8")

        try:
            print(f"{name}: {students_from_csv(path)}")
        except ValueError as error:
            print(f"{name}: {type(error).__name__}: {error}")

    try:
        students_from_csv(Path(directory) / "missing.csv")
    except FileNotFoundError as error:
        print(type(error).__name__)
```

Результат:

```text
bad_header: ValueError: Неверный заголовок CSV: ['fio', 'birthdate', 'group', 'score']. Ожидалось: ['fio', 'birthdate', 'group', 'gpa']
extra_column: ValueError: Строка 2: лишние столбцы в CSV
empty_gpa: ValueError: Строка 2: отсутствует значение 'gpa'
missing_gpa: ValueError: Строка 2: отсутствует значение 'gpa'
text_gpa: ValueError: Строка 2: 'gpa' должно быть числом
bad_gpa: ValueError: Строка 3: Поле 'gpa' должно быть в диапазоне от 0 до 5, получено: 7.0
bad_date: ValueError: Строка 2: Некорректная или несуществующая дата рождения: '2007-02-30'
empty_file: []
header_only: []
FileNotFoundError
```

В примере `bad_gpa` первая запись корректна, но функция останавливается на второй записи (третьей строке CSV). Значение в сообщении отображается как `7.0`, поскольку преобразование в `float` выполняется до проверки диапазона.

## Итоги

Реализована модель студента на основе словаря, проверка типов и значений, расчёт возраста, форматирование и обновление записей без изменения исходных данных. Реализованы сохранение и загрузка JSON, а также чтение CSV. Для файлов применяется строгая обработка ошибок: некорректные записи не пропускаются, а исключения содержат причину и, где применимо, номер записи или строки. Приведены примеры корректных, граничных и некорректных входных данных.
