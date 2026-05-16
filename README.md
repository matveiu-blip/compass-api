# Compass Academic Hub — Backend API

FastAPI + SQLite бэкенд для платформы Compass College.

## Стек
- **FastAPI** — веб-фреймворк
- **SQLAlchemy** — ORM
- **SQLite** — база данных
- **python-jose** — JWT авторизация
- **passlib[bcrypt]** — хэширование паролей

## Структура проекта

```
compass_api/
├── app/
│   ├── main.py              # точка входа FastAPI
│   ├── core/
│   │   ├── config.py        # настройки (SECRET_KEY, DB URL)
│   │   ├── database.py      # подключение к БД, get_db()
│   │   ├── security.py      # JWT, bcrypt
│   │   └── dependencies.py  # get_current_user, require_teacher
│   ├── models/
│   │   ├── user.py          # User (student | teacher)
│   │   ├── course.py        # Course, Enrollment
│   │   └── assignment.py    # Assignment, Submission
│   ├── schemas/
│   │   ├── user.py          # Pydantic schemas
│   │   ├── auth.py
│   │   ├── course.py
│   │   └── assignment.py
│   └── routers/
│       ├── auth.py          # /auth/register, /auth/login, /auth/me
│       ├── users.py         # /users/
│       ├── courses.py       # /courses/
│       └── assignments.py   # /assignments/
├── seed.py                  # демо-данные
├── requirements.txt
└── README.md
```

## Модели БД

```
User (student | teacher)
 └── Course (teacher creates many courses)
      └── Assignment (teacher creates assignments per course)
           └── Submission (student submits work)
 └── Enrollment (student ↔ course many-to-many)
```

## Быстрый старт

```bash
# 1. Клонировать репозиторий
git clone https://github.com/<your-username>/compass-api.git
cd compass-api

# 2. Создать виртуальное окружение
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Запустить сервер
uvicorn app.main:app --reload

# 5. (Опционально) Заполнить демо-данными
python seed.py
```

Swagger UI: **http://127.0.0.1:8000/docs**

## API Endpoints

### Auth
| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/auth/register` | Регистрация (student/teacher) |
| POST | `/auth/login` | Вход (email/username + password) → JWT |
| GET | `/auth/me` | Данные о себе (id, email, full_name) |

### Users
| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/users/` | Список всех пользователей |
| GET | `/users/{id}` | Конкретный пользователь |
| PATCH | `/users/{id}` | Обновить свой профиль |
| DELETE | `/users/{id}` | Деактивировать аккаунт |

### Courses
| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/courses/` | Все курсы |
| GET | `/courses/my` | Мои курсы (teacher: created / student: enrolled) |
| GET | `/courses/{id}` | Конкретный курс |
| POST | `/courses/` | Создать курс (teacher) |
| PATCH | `/courses/{id}` | Обновить курс (teacher) |
| DELETE | `/courses/{id}` | Удалить курс (teacher) |
| POST | `/courses/{id}/enroll` | Записаться на курс (student) |
| DELETE | `/courses/{id}/enroll` | Отписаться от курса (student) |

### Assignments
| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/assignments/` | Все задания (фильтр: `?course_id=1`) |
| GET | `/assignments/my` | Мои задания |
| GET | `/assignments/{id}` | Конкретное задание |
| POST | `/assignments/` | Создать задание (teacher) |
| PATCH | `/assignments/{id}` | Обновить задание (teacher) |
| DELETE | `/assignments/{id}` | Удалить задание (teacher) |
| POST | `/assignments/{id}/submit` | Сдать работу (student) |
| GET | `/assignments/{id}/submissions` | Список сдач |
| PATCH | `/assignments/submissions/{id}/grade` | Выставить оценку (teacher) |
| GET | `/assignments/submissions/my` | Мои сдачи (student) |

## Демо аккаунты (после `python seed.py`)

| Роль | Email | Username | Пароль |
|------|-------|----------|--------|
| Teacher | aziza@compass.kg | aziza | teacher123 |
| Teacher | nuriya@compass.kg | nuriya | teacher123 |
| Student | m.ulbashev@compass.kg | matvey | student123 |
| Student | aizat@compass.kg | aizat | student123 |

## Авторизация в Swagger

1. Открой `http://127.0.0.1:8000/docs`
2. Нажми `POST /auth/login`, введи `{"login": "matvey", "password": "student123"}`
3. Скопируй `access_token`
4. Нажми кнопку **Authorize** (замочек) в правом верхнем углу
5. Введи `Bearer <твой токен>`
6. Теперь все запросы авторизованы ✅

## Подключение фронтенда

В `compass_hub_v2.html` замени базовый URL на:
```js
const API = "http://127.0.0.1:8000";

// Login
const res = await fetch(`${API}/auth/login`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ login: "matvey", password: "student123" })
});
const { access_token } = await res.json();

// Authenticated request
const courses = await fetch(`${API}/courses/my`, {
  headers: { Authorization: `Bearer ${access_token}` }
});
```
