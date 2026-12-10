> Историческая инструкция Assignment 6. Для текущей версии используйте корневой README.md: теперь требуется JWT.

# LearnData — Assignment 6

LearnData — учебная платформа для Data Wrangling и Data Visualization: курсы, лекции, практики, решения студентов, ручное оценивание и прогресс. Эта версия расширяет существующий FastAPI backend из Assignment 5.

**Основное изменение:** вместо глобальных словарей используется PostgreSQL через SQLAlchemy 2. Схему создаёт Alembic; Pydantic 2 проверяет запросы. Все три workflow Assignment 5 и прежние URL сохранены.

## 1. Быстрый запуск с PostgreSQL

Нужны Python 3.11–3.13 (локальная проверка выполнена на 3.13), Docker с Compose и свободные порты 5432 и 8000. Docker запускает только PostgreSQL; FastAPI работает в Python-окружении на компьютере.

Распакуйте ZIP. Откройте терминал **в папке `learndata`**, где находятся `requirements.txt`, `compose.yaml` и `alembic.ini`.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
docker compose up -d --wait db
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
docker compose up -d --wait db
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Вариант Windows не требует активации окружения или изменения ExecutionPolicy. Если Compose не поддерживает `--wait`, используйте `docker compose up -d db`, затем `docker compose ps` и дождитесь состояния healthy.

Откройте:

- Swagger: <http://127.0.0.1:8000/docs>
- OpenAPI: <http://127.0.0.1:8000/openapi.json>
- Проверка соединения с БД: <http://127.0.0.1:8000/health>

При первом старте загрузятся 1 курс, 13 лекций, 5 практик и 2 студента. Повторный старт не сбрасывает записи и не дублирует материалы. Все материалы исходного архива сохранены в `materials/`.

### Настройки `.env`

```dotenv
DATABASE_URL=postgresql+psycopg://learndata:learndata_dev@localhost:5432/learndata
LEARNDATA_SEED=1
```

`DATABASE_URL` задаёт драйвер, пользователя, пароль, адрес и имя базы. Переменная окружения процесса имеет приоритет над `.env`. Используйте префикс `postgresql+psycopg://` для установленного драйвера psycopg 3. Специальные символы в пароле URL нужно percent-encode.

`LEARNDATA_SEED=0` отключает автоматическое заполнение; существующие данные остаются. Начальные материалы можно загрузить отдельно командой `python -m app.seed`. Seed выполняется одной транзакцией и пропускается, если уже есть хотя бы курс или студент. Он не предназначен для обновления материалов в существующей базе: для этого используйте API.

Пароль в Compose — демонстрационный для локального задания. `.env` исключён из Git; шаблон `.env.example` включён. При изменении пароля согласуйте `.env` с настройкой PostgreSQL. Изменение `POSTGRES_PASSWORD` в Compose само по себе не меняет пароль в уже созданном volume.

### Если PostgreSQL уже установлен

Создайте пользователя и базу через pgAdmin либо psql под администратором:

```sql
CREATE ROLE learndata LOGIN PASSWORD 'learndata_dev';
CREATE DATABASE learndata OWNER learndata;
```

Укажите соответствующий URL в `.env`, выполните `python -m alembic upgrade head`, затем запустите Uvicorn. Docker в этом варианте не нужен. Если порт 5432 занят и нужен отдельный контейнер, измените проброс Compose на `127.0.0.1:5433:5432` и порт URL на `5433`.

## 2. Что изменено

| Файл / папка | Назначение изменения |
|---|---|
| `app/database.py` | Engine, чтение `.env`, фабрика SQLAlchemy Session, commit/rollback и закрытие сессии |
| `app/models.py` | 7 ORM-моделей, внешние ключи, отношения, индексы и CHECK/UNIQUE-ограничения |
| `app/repositories.py` | SQLAlchemy CRUD: SELECT, INSERT, DELETE; UPDATE отслеживается ORM |
| `app/services/` | Прежние правила используют репозитории и ORM; публичные операции выполняются транзакционно |
| `app/routers/` | Прежние URL и ответы; синхронные обработчики для синхронного драйвера БД |
| `app/schemas/` | Сохранены Pydantic-схемы; оценка дополнительно отклоняет NaN/Infinity |
| `app/main.py` | Версия 2.0.0, seed в lifespan, проверка БД в `/health`, общая схема ошибки 422 |
| `app/seed.py` | Атомарное первоначальное заполнение без сброса существующей базы |
| `alembic/` и `alembic.ini` | Полная начальная миграция и конфигурация Alembic |
| `.env.example`, `compose.yaml` | Воспроизводимый локальный запуск PostgreSQL 16 |
| `tests/` | Прежние проверки адаптированы к БД; добавлены persistence, rollback, constraints, migrations, concurrency |
| `.github/workflows/tests.yml` | Автоматическая проверка на PostgreSQL 16 при push / pull request |
| `docs/` | Отчёт о фактических проверках, схема БД и исторический README Assignment 5 |

Глобального in-memory хранилища и Python-счётчиков ID больше нет. Значения ID назначает СУБД. Прежние записи, которые находились только в памяти старого запущенного приложения, автоматически перенести нельзя: в ZIP их нет. В новой версии сохраняются все новые записи и начальные материалы.

## 3. Таблицы и отношения

```mermaid
erDiagram
    courses ||--o{ lectures : contains
    courses ||--o{ practices : contains
    lectures o|--o{ practices : prerequisite
    students ||--o{ enrollments : registers
    courses ||--o{ enrollments : accepts
    enrollments ||--o{ lecture_completions : progress
    lectures ||--o{ lecture_completions : completed
    enrollments ||--o{ submissions : submits
    practices ||--o{ submissions : receives
```

| Таблица | Что хранит | Основные ограничения |
|---|---|---|
| `courses` | Название, описание, уровень, теги, статус, время создания/изменения | Название уникально без учёта регистра; допустимые level/status |
| `lectures` | Курс, текст, материалы, темы, порядок, длительность, статус | FK курса; уникальный порядок внутри курса; положительная длительность |
| `practices` | Курс, необязательная лекция, задания, dataset, баллы, попытки | Лекция из того же курса; уникальное название внутри курса; баллы 1–100, попытки 1–10 |
| `students` | Имя, email, дата регистрации | Email уникален без учёта регистра |
| `enrollments` | Студент, курс, статус, итоговый результат | Одна запись на пару student/course; FK; завершённый курс имеет итог и время завершения |
| `lecture_completions` | Запись на курс, лекция, курс, время прохождения | Составной PK enrollment/lecture; оба объекта относятся к одному курсу |
| `submissions` | Запись на курс, студент, курс, практика, попытка, ответ, оценка | Согласованные составные FK; уникальный номер попытки; не более одной ожидающей оценки работы на практику |

Отношения one-to-many реализованы через `relationship()`, например `Course.lectures`, `Student.enrollments`, `Enrollment.submissions`. Теги, темы, списки файлов и пунктов задания хранятся как JSON; прогресс лекций — в отдельной реляционной таблице, а не JSON-словаре. Время в PostgreSQL — `TIMESTAMP WITH TIME ZONE`.

Ограничения базы дополняют сервисные правила. Например, проверка «оценка не выше max_points конкретной практики», порядок лекций, условия публикации и лимит попыток выполняются в сервисах; FK/UNIQUE/CHECK защищают структуру данных. Прямые произвольные SQL-записи не заменяют API и могут обходить правила, которые зависят от состояния других строк.

Удаление курса разрешено только без enrollment; его практики удаляются перед лекциями, затем сам курс. Студента с enrollment удалить нельзя. Удаление активной записи на курс удаляет её решения и прогресс; завершённая запись сохраняется как история. Лекции с прогрессом или зависимыми практиками и практики с решениями защищены от удаления.

## 4. Как проходит запрос

1. Router принимает HTTP-запрос, Pydantic проверяет структуру и значения.
2. Сервис открывает транзакцию через `@transactional` и проверяет бизнес-правила.
3. Репозиторий получает/создаёт/удаляет ORM-объекты. Изменения атрибутов SQLAlchemy превращает в UPDATE.
4. При успехе выполняются flush и commit; при исключении — rollback. Сессия закрывается в обоих случаях.
5. Ответ превращается в обычные данные до закрытия сессии, а Pydantic формирует прежний API-контракт.

Вложенные вызовы сервисов используют одну и ту же сессию через ContextVar. Например, весь seed либо записывается целиком, либо не записывается вовсе. Общей Session между запросами нет. Методы доступа `record["field"]` в ORM-моделях сохраняют удобный синтаксис старых бизнес-правил; это работа с ORM-атрибутами, а не in-memory storage.

Для конкурентных операций PostgreSQL используется транзакционная advisory-блокировка с постоянным ключом: сервисные операции сериализуются между процессами. Это простой способ исключить гонки «проверить → изменить» в учебном проекте. Он ограничивает пропускную способность, включая чтение. При развитии платформы следует перейти к блокировкам конкретных строк и SQL-фильтрации/пагинации: сейчас фильтры старых workflow применяются в Python к результатам SELECT.

## 5. Миграции Alembic

```bash
python -m alembic current
python -m alembic history
python -m alembic upgrade head
python -m alembic check
```

Начальная ревизия: `8c3bb2e5ee7f`. Она явно создаёт таблицы, ключи и индексы и не импортирует изменяемые ORM-модели. При старте FastAPI не вызывается `create_all`: миграции необходимо применить заранее.

Для будущего изменения модели:

```bash
python -m alembic revision --autogenerate -m "Describe schema change"
# Проверить созданный файл вручную, включая upgrade и downgrade.
python -m alembic upgrade head
python -m alembic check
```

Команда `python -m alembic downgrade base` удаляет все таблицы приложения и данные. Используйте её только на одноразовой тестовой базе для проверки миграций. После неё `upgrade head` восстанавливает схему, но не удалённые пользовательские записи.

## 6. Сохранённые workflow Assignment 5

**Публикация:** `draft → published → archived`. Лекция требует минимум 20 символов содержимого. Практика со связанной лекцией публикуется только после неё. Курс требует хотя бы одну опубликованную лекцию. Лекцию с опубликованными зависимыми практиками архивировать нельзя.

**Запись и прогресс:** студент записывается на опубликованный курс один раз. Лекции проходят по порядку; повторное прохождение отклоняется. `/progress` показывает завершённые лекции, следующую лекцию, практики и blockers.

**Решения и завершение:** решение можно отправить только для опубликованной практики своего курса после prerequisite-лекции. Пока предыдущее решение ожидает оценки, новое запрещено. Оценка выставляется один раз и не превышает max_points. Учитывается лучшая попытка. Завершение требует всех лекций, оценённых практик без ожидающих работ и минимум 60%. Буквы: A ≥ 90%, B ≥ 80%, C ≥ 70%, D ≥ 60%. Leaderboard сохранён.

`ready_to_complete` сохраняет прежнюю семантику Assignment 5: завершены учебные элементы и нет blockers; итоговую проверку проходного балла выполняет `/complete`.

## 7. Проверка через Swagger — пошагово

Откройте `/docs`, раскройте маршрут, нажмите **Try it out**, заполните параметры и JSON, нажмите **Execute**. Смотрите именно **Server response**, а не Example Value.

Ниже для краткости используются ID начальной пустой базы: курс 1, студенты 1/2, лекции 1–13, практики 1–5. Если база уже использовалась, сначала получите актуальные ID через GET. ID не обязаны идти без пропусков.

### A. Основной учебный сценарий

| Шаг | Запрос / данные | Ожидается |
|---|---|---|
| 1 | `GET /courses`, `GET /courses/1/lectures`, `GET /courses/1/practices` | 200; 1 курс, 13 лекций, 5 практик |
| 2 | `POST /enrollments`, `{"student_id":1,"course_id":1}` | 201; сохраните enrollment id как E |
| 3 | Повторить запись того же студента | 409 |
| 4 | Запись `student_id:99999` | 404 |
| 5 | `POST /enrollments/E/lectures/2/complete` до лекции 1 | 409 |
| 6 | Завершить лекцию 1, затем 2 | 200 на каждый запрос |
| 7 | `POST /enrollments/E/submissions`, `{"practice_id":1,"answer":"My cleaned data and explanation"}` | 201; сохраните submission id как S |
| 8 | Повторить отправку до оценивания | 409 |
| 9 | `PATCH /submissions/S/grade`, `{"score":99}` | 422, так как max_points = 10 |
| 10 | Тот же PATCH, `{"score":8,"feedback":"Good work"}` | 200 |
| 11 | Повторить оценивание | 409 |
| 12 | `GET /enrollments/E/progress` | 200, оставшиеся blockers |
| 13 | `POST /enrollments/E/complete` сейчас | 409 |
| 14 | Последовательно завершить лекции 3–13 | 200 |
| 15 | Отправить практики 2–5; каждую оценить на 8 | 201 при отправке, 200 при оценке |
| 16 | `POST /enrollments/E/complete` | 200, final_score 80, final_grade B |
| 17 | `GET /courses/1/leaderboard` | 200, студент в рейтинге |
| 18 | `DELETE /enrollments/E` завершённой записи | 409 |

### B. CRUD и отрицательные случаи

Создайте временный курс:

```json
{"title":"Swagger CRUD Course","description":"Disposable test","tags":["pandas"]}
```

`POST /courses` → 201. Затем `GET /courses/C` → 200; `PATCH /courses/C` с `{"description":"Updated"}` → 200; повторный POST с тем же названием в другом регистре → 409. `POST /courses/C/publish` без опубликованных лекций → 422. `DELETE /courses/C` → 204; последующий GET → 404.

Для проверки связанного CRUD создайте другой временный курс и добавьте лекцию:

```json
{"title":"Test Lecture","content":"Enough content to publish this lecture.","order":1}
```

Создайте практику с её `lecture_id`:

```json
{"title":"Test Practice","tasks":["Clean the dataset"],"lecture_id":1,"max_points":10}
```

Подставьте реальный ID лекции. Проверьте GET/PATCH для лекции и практики, затем DELETE практики, DELETE лекции и DELETE курса. Ссылка на лекцию чужого курса → 422; несуществующая лекция → 404. Удаление лекции при существующей связанной практике → 409.

`POST /students` с `{"name":"Demo Student","email":"demo@example.com"}` → 201; GET/PATCH имени → 200; DELETE без enrollment → 204. Повторный email → 409. Для активной enrollment DELETE → 204 и удаляет её решения/прогресс; GET после удаления → 404.

Дополнительно: `POST /courses` с `{"title":"ab"}` → 422; PATCH с `{}` или `{"title":null}` → 422; GET неизвестного ID → 404; `GET /courses?limit=0` → 422. Для практики `lecture_id:null` разрешён, для обязательного названия null запрещён.

Единый формат ошибки:

```json
{"error":"conflict","message":"Student is already enrolled in this course","details":null}
```

404 — объект не найден; 409 — конфликт состояния/дубликат; 422 — невалидный запрос либо нарушение бизнес-правила. `/health` возвращает 503 при недоступности базы.

### C. Доказательство persistence

1. Создайте студента через Swagger и сохраните ID. Измените описание курса. Пройдите хотя бы одну лекцию.
2. Остановите Uvicorn через Ctrl+C и запустите той же командой с той же `.env`.
3. GET студента, курса и enrollment должен вернуть сохранённые значения и `completed_lecture_ids`.
4. Для дополнительной проверки остановите и запустите БД: `docker compose stop db`, затем `docker compose start db`; дождитесь healthy и повторите GET.
5. Данные находятся в именованном Docker volume `postgres_data`. Обычный `docker compose down` сохраняет volume. `docker compose down -v` удаляет его вместе с данными.

Сохраните скриншоты успешного запроса, ошибки 404/409/422, прогресса, результата после перезапуска и `alembic current`. Это пригодится для демонстрации преподавателю.

## 8. Автоматические тесты

Из папки проекта:

```bash
python -m pytest -q
```

По умолчанию тесты создают временный **файл SQLite** с включёнными FK, применяют настоящую Alembic-миграцию и не используют рабочий `DATABASE_URL` из `.env`. Это быстрый локальный прогон; SQLite не заменяет проверку PostgreSQL.

Для PostgreSQL создайте **отдельную одноразовую** базу:

```bash
docker compose exec db createdb -U learndata learndata_test
```

macOS/Linux:

```bash
TEST_DATABASE_URL=postgresql+psycopg://learndata:learndata_dev@localhost:5432/learndata_test python -m pytest -q
```

Windows PowerShell:

```powershell
$env:TEST_DATABASE_URL="postgresql+psycopg://learndata:learndata_dev@localhost:5432/learndata_test"
.\.venv\Scripts\python.exe -m pytest -q
Remove-Item Env:TEST_DATABASE_URL
```

**Тесты очищают таблицы выбранной тестовой базы перед каждым тестом. Не направляйте TEST_DATABASE_URL на рабочую базу.** Если `learndata_test` уже существует, повторять createdb не требуется.

Фактический локальный результат: **36 passed, 1 skipped**. Пропущена проверка одновременной отправки решений, предназначенная только для PostgreSQL. PostgreSQL/Docker в среде подготовки отсутствовали; CI-файл подготовлен, но результат GitHub Actions ещё не получен. Подробности — `docs/TEST_REPORT_RU.md`.

## 9. Как загрузить в общий Git-репозиторий и сдать

### Если общий репозиторий уже есть

1. Клонируйте его или откройте актуальную локальную копию. Проверьте незакоммиченные изменения через `git status`.
2. Создайте ветку `assignment-6-postgresql`.
3. Перенесите содержимое папки `learndata` из архива в корень существующего backend. Сохраните `.git`; не копируйте локальные `.env`, `.venv` или базы.
4. Добавьте новые файлы, включая `.github/workflows/tests.yml`, `.env.example`, `alembic.ini` и всю папку `alembic/versions`.

```bash
git switch -c assignment-6-postgresql
git status
git add app tests alembic alembic.ini requirements.txt compose.yaml .env.example .gitignore README.md docs .github
git diff --cached --stat
git commit -m "Assignment 6: persist LearnData in PostgreSQL with SQLAlchemy and Alembic"
git push -u origin assignment-6-postgresql
```

Откройте Pull Request в GitHub. Дождитесь успешного workflow **LearnData PostgreSQL tests**, затем объедините PR по правилам команды. Если backend находится в подпапке монорепозитория, задайте в workflow `defaults.run.working-directory` на эту папку, а сам `.github/workflows` разместите в корне репозитория.

### Если репозитория ещё нет

Создайте пустой репозиторий команды на GitHub. В папке проекта:

```bash
git init
git add .
git status
git commit -m "Assignment 6: LearnData PostgreSQL backend"
git branch -M main
git remote add origin https://github.com/YOUR_TEAM/YOUR_REPOSITORY.git
git push -u origin main
```

Замените `YOUR_TEAM/YOUR_REPOSITORY` на реальный адрес. Перед коммитом проверьте, что `.env` и `.venv` не попали в staged files. Внесите реальные имена участников и распределение работы в описание PR/репозитория; не приписывайте участникам несуществующие коммиты.

В Moodle сдаётся **ссылка на общий Git-репозиторий**, одна от команды. ZIP — удобный комплект для переноса, но не заменяет repository link. У преподавателя должен быть доступ к репозиторию. Фактическая публикация в GitHub и отправка в Moodle из этой задачи не выполнялись: адрес репозитория не был указан.

## 10. Частые проблемы

| Симптом | Что проверить |
|---|---|
| Connection refused | Запущен ли Docker/PostgreSQL, правильны ли host и port, `docker compose ps`, `docker compose logs db` |
| Password authentication failed | Совпадают ли пользователь/пароль URL с уже созданной базой; учтите сохранённый volume |
| Relation does not exist | Выполнен ли `python -m alembic upgrade head` для того же DATABASE_URL |
| Запустился другой Python | Используйте `python -m ...` из активного `.venv`, на Windows — полный путь к его python.exe |
| Swagger пустой при доступном `/openapi.json` | Стандартный Swagger загружает JS/CSS с CDN; проверьте доступность CDN в браузере |
| Seed не добавил материалы | Уже существует курс или студент; seed намеренно не дополняет пользовательскую базу |
| После изменения `.env` используется старая БД | Проверьте экспортированный DATABASE_URL процесса и перезапустите сервер |
| Удаление вернуло 409 | Проверьте связанные записи; для используемых учебных материалов предусмотрено архивирование |

## 11. Границы проекта и материалы для защиты

Как и в Assignment 5, authentication/roles не реализованы; ответы и ссылки на notebooks хранятся для ручной оценки. Backend не исполняет студенческий Python-код. Пути `materials/...` указывают на локальные файлы, отдельного download endpoint нет. Это учебный backend, а не полностью готовая публичная платформа.

Краткое объяснение на защите: «Мы заменили временные словари PostgreSQL-базой. SQLAlchemy отображает сущности в таблицы и управляет сессиями. Alembic воспроизводит схему. Pydantic проверяет входные запросы. Роутеры остались тонкими, бизнес-правила сохранены в сервисах. Внешние ключи, уникальные ограничения и транзакции предотвращают несогласованные записи; прогресс и решения сохраняются после перезапуска».

Для технических деталей использованы официальные руководства: [SQLAlchemy: сессии и транзакции](https://docs.sqlalchemy.org/en/20/orm/session_basics.html), [Alembic: миграции](https://alembic.sqlalchemy.org/en/latest/tutorial.html).
