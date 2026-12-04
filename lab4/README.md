# Лабораторная работа №4: Архитектура приложения с разделением слоёв

## Автор

**ФИО:** Владимирова Елизавета Константиновна

**Группа:** ЗМО-РБД1

## Описание задания

Рефакторинг REST API для сущности `User` с разделением на слои `Handler` / `Service` / `Repository`, внедрением зависимостей (`Dependency Injection` через `Depends`), вынесением конфигурации в переменные окружения и подключением базы данных через SQLAlchemy (`SQLite`).

Документация API (Swagger UI): http://localhost:8004/docs  
OpenAPI-спецификация: http://localhost:8004/openapi.json

## Как запустить проект

1. Клонировать репозиторий и перейти в директорию лабораторной работы:

```bash
git clone [https://github.com/Kantanistka/web2026.git](https://github.com/Kantanistka/web2026.git)
cd web2026/lab4
```

2. Собрать и запустить контейнер:

```bash
docker-compose up -d --build
```

Открыть в браузере: http://localhost:8004/docs

## Содержимое проекта

* `app/main.py` — точка входа приложения, подключение роутера, инициализация БД и обработчики ошибок
* `app/routers/users.py` — слой `Handler`: HTTP-эндпоинты для работы с пользователями
* `app/services/user_service.py` — слой `Service`: бизнес-правила и проверки логики
* `app/repositories/user_repository.py` — слой `Repository`: работа с таблицей `users` через SQLAlchemy
* `app/dependencies.py` — сборка зависимостей через `Depends` (`Dependency Injection`)
* `app/config.py` — загрузка настроек из переменных окружения (`APP_NAME`, `APP_VERSION`, `DATABASE_URL`, `LOG_LEVEL`)
* `app/database.py` и `app/models.py` — подключение к БД, сессии и ORM-модель `UserModel`
* `app/schemas.py` и `app/exceptions.py` — Pydantic-схемы валидации и доменные исключения
* `app/logging_setup.py` — настройка логирования в консоль и `logs/errors.log`
* `requirements.txt` — зависимости Python-приложения
* `Dockerfile` — инструкция сборки Docker-образа
* `docker-compose.yml` — конфигурация сервиса, переменные окружения, проброс порта `8004:8000` и volumes для `./data` и `./logs`
* `openapi.json` — актуальная OpenAPI-спецификация API
* `data/users.db` — файл базы данных SQLite
* `logs/errors.log` — лог ошибок приложения
* `screenshots/` — скриншоты проверки функциональности, сохранения данных в БД и обработки ошибок

---

**Результат:** Выполнено разделение приложения на слои `Handler` / `Service` / `Repository` с использованием `Dependency Injection`, настроена конфигурация через переменные окружения и подключена база данных на базе SQLAlchemy с сохранением данных между перезапусками контейнера.