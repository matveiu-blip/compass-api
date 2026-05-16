from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # JWT
    SECRET_KEY: str = "compass-super-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # Database
    DATABASE_URL: str = "sqlite:///./compass.db"

    # App
    APP_TITLE: str = "Compass Academic Hub API"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = """
## Compass Academic Hub — Backend API

Платформа для управления учёбой в Compass College.

### Роли пользователей
- **student** — студент: может смотреть курсы, сдавать задания
- **teacher** — преподаватель: создаёт курсы, задания, выставляет оценки

### Авторизация
Используйте `/auth/login` для получения JWT токена.
Вставьте токен в кнопку **Authorize** (формат: `Bearer <token>`).
"""

    class Config:
        env_file = ".env"


settings = Settings()
