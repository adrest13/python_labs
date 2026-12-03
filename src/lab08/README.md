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

При вводе битых данных вызывается `KeyError` или `ValueError`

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

Содержимое файла:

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

`JSONDecodeError` — исключение библиотеки `json`, являющееся подклассом `ValueError`. Отсутствующий файл вызывает `FileNotFoundError`.

### Проверка записи некорректных данных в JSON

При наличии битой записи файл не открывается для записи, поскольку валидация выполняется раньше. Пустой список, напротив, является допустимым входным значением.

## Дополнительное задание - чтение CSV

### Функция `students_from_csv`

Открывает CSV-файл в кодировке UTF-8 и использует `csv.DictReader`. Проверяет набор полей заголовка, затем обрабатывает строки по очереди. 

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

### Проверка битых CSV-файлов

При неверном заголовке, лишнем значении в строке, отсутствующем или нечисловом GPA и при нарушении ограничений модели чтение прекращается. Проверочный скрипт создаёт временные CSV с каждым видом ошибки.

