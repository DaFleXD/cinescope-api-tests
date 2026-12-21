# Автотесты Cinescope

Экзамен по модулю 4. В [test_movies.py](tests/test_movies.py) — создание,
чтение, редактирование и удаление фильма. В [test_movies_list.py](tests/test_movies_list.py) —
фильтры, сортировка и пагинация `GET /movies`.

## Как запустить

Нужен Python 3.11 или новее. Откройте PowerShell в корне проекта и выполните
три команды.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -m public -q
```

Так можно проверить API без логина. Для полного запуска скопируйте
[`.env.example`](.env.example) в `.env` и заполните `CINESCOPE_EMAIL` и
`CINESCOPE_PASSWORD`. Подойдёт учётная запись с ролью `SUPER_ADMIN`
из урока «Знакомимся с Cinescope».

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

В PyCharm выберите интерпретатор из `.venv`. В Linux и macOS окружение
создаётся командой `python3 -m venv .venv`, путь к Python — `.venv/bin/python`.

## Как проверить отдельный сценарий

Эта команда покажет запросы к API при проверке сразу нескольких фильтров.

```powershell
.\.venv\Scripts\python.exe -m pytest -k test_combined_filters --log-cli-level=INFO
```

Тест создаёт фильм и ищет его по городу, жанру и цене. Сначала проверяет,
что в выдаче есть ID этого фильма, затем сверяет каждую запись с фильтрами.
Без первой проверки тест прошёл бы даже с пустым списком.

[Фикстура `created_movie`](tests/conftest.py) удаляет за собой фильм, даже если
проверка упала. Для сценариев с `404` используется ID уже удалённого тестового
фильма. Так тесты не затрагивают чужие записи на общем стенде.

Документация стенда — [Movies API](https://api.dev-cinescope.f5qa.ru/swagger)
и [Auth API](https://auth.dev-cinescope.f5qa.ru/swagger).
