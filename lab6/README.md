# Лабораторная работа №6: Аутентификация и работа с базой данных

## Автор

**ФИО:** Владимирова Елизавета Константиновна

**Группа:** ЗМО-РБД1

## Описание задания

Реализация JWT-аутентификации (`bcrypt` + `PyJWT`), работы с профилями пользователей, CRUD-операций над пользователями с параметризованными запросами SQLAlchemy и управления схемой базы данных через миграции `Alembic`.

Документация API (Swagger UI): http://localhost:8006/docs  
OpenAPI-спецификация: http://localhost:8006/openapi.json

## Как запустить проект

1. Клонировать репозиторий и перейти в директорию лабораторной работы:

```bash
git clone [https://github.com/Kantanistka/web2026.git](https://github.com/Kantanistka/web2026.git)
cd web2026/lab6
```

2. Собрать и запустить контейнер (миграции применяются автоматически при старте):

```bash
docker-compose up -d --build
```

3. Проверить текущую миграцию базы данных:

```bash
docker-compose exec api_lab6 alembic current
```

Открыть в браузере: http://localhost:8006/docs

## Содержимое проекта

* `alembic/` и `alembic.ini` — конфигурация и миграции схемы БД (`users` и `profiles`)
* `app/auth.py` — хэширование паролей через `bcrypt` и выпуск/проверка JWT-токенов
* `app/routers/auth.py`, `app/routers/profile.py`, `app/routers/users.py` — HTTP-обработчики (`Handler`)
* `app/services/auth_service.py`, `app/services/profile_service.py`, `app/services/user_service.py` — бизнес-логика (`Service`)
* `app/repositories/user_repository.py`, `app/repositories/profile_repository.py` — параметризованные запросы к БД (`Repository`)
* `app/dependencies.py` — внедрение зависимостей и проверка Bearer-токена (`get_current_user`)
* `app/models.py`, `app/schemas.py`, `app/config.py`, `app/database.py`, `app/exceptions.py`, `app/logging_setup.py`, `app/main.py` — модели БД, схемы, конфигурация, подключение к БД, обработка ошибок и логирование
* `Dockerfile` и `docker-compose.yml` — сборка и запуск контейнера на порту `8006:8000`
* `openapi.json` — актуальная OpenAPI-спецификация API
* `screenshots/` — скриншоты проверки миграций, JWT-аутентификации, профилей и CRUD-операций

---

**Результат:** Реализована аутентификация с JWT и хэшированием паролей, добавлены профили пользователей и CRUD-эндпоинты с параметризованными запросами к БД, настроены миграции схемы через Alembic.