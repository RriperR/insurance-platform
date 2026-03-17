# Страховая платформа API

Backend-сервис для учебного проекта страховой компании на Django + DRF.

Сервис уже умеет:
- регистрировать и аутентифицировать пользователей по JWT;
- отдавать публичный каталог страховых продуктов;
- создавать и обрабатывать заявки на страхование;
- создавать платежи и подтверждать оплату;
- выпускать страховые полисы после подтверждения оплаты;
- предоставлять интерактивную документацию API через Swagger UI и ReDoc.

## Технологии

- Python 3.10+
- Django 5
- Django REST Framework
- PostgreSQL
- Docker Compose
- `uv` для управления зависимостями
- `ruff`, `mypy`, `pytest`

## Быстрый старт

1. Создай локальный `.env`:

```bash
copy .env.example .env
```

2. Подними стек:

```bash
docker compose up --build
```

3. Открой документацию:

- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- ReDoc: `http://127.0.0.1:8000/api/redoc/`
- OpenAPI schema: `http://127.0.0.1:8000/api/schema/`

API будет доступен по адресу `http://127.0.0.1:8000/api/`.

## Как тестировать API без Postman

Основной сценарий через Swagger UI:

1. Открой `POST /api/auth/register/` и создай пользователя.
2. Открой `POST /api/auth/login/` и получи `access` token.
3. Нажми кнопку `Authorize`.
4. Передай токен в формате `Bearer <access_token>`.
5. Вызывай защищенные эндпоинты прямо из интерфейса Swagger.

## Пользователи для backoffice

Для ручек менеджера и администратора нужны пользователи с соответствующими ролями.

Создать их можно внутри контейнера:

```bash
docker compose exec web uv run python manage.py shell
```

```python
from apps.accounts.models import User, UserRole

User.objects.create_user(
    email="admin@example.com",
    password="password123",
    full_name="Admin",
    role=UserRole.ADMIN,
)

User.objects.create_user(
    email="manager@example.com",
    password="password123",
    full_name="Manager",
    role=UserRole.MANAGER,
)
```

## Основные группы эндпоинтов

- `auth`: регистрация, логин, текущий пользователь
- `profile`: просмотр и обновление профиля
- `users`: административное управление пользователями и их статусами
- `products`: публичный каталог и административное управление продуктами
- `applications`: заявки клиента и backoffice-обработка
- `payments`: создание и подтверждение оплаты
- `policies`: просмотр и получение данных выпущенного полиса

## Полезные команды

Локальная разработка:

```bash
uv sync --all-groups
uv run python manage.py migrate --settings=config.settings.test
uv run python manage.py runserver --settings=config.settings.test
```

Проверки:

```bash
make check
```

Остановка контейнеров:

```bash
docker compose down --remove-orphans
```

## Структура проекта

```text
src/
  apps/
    accounts/
    products/
    applications/
    payments/
    policies/
    common/
  config/
    settings/
```

Архитектурный blueprint лежит в `docs/architecture.md`.

## Текущее состояние

Проект находится на стадии рабочего backend-прототипа:
- ключевые бизнес-потоки уже реализованы;
- документация API доступна из браузера;
- базовые тесты и проверки проходят;
- фронтенд в репозитории отсутствует.
