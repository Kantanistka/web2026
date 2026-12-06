# Лабораторная работа №5: Тестирование API

## Автор

**ФИО:** Владимирова Елизавета Константиновна

**Группа:** ЗМО-РБД1

## Описание задания

Покрытие REST API из четвёртой лабораторной работы автоматическими тестами с использованием `pytest`: написание unit-тестов для бизнес-логики (`UserService`) с применением `mocks`, интеграционных тестов для HTTP-эндпоинтов через `TestClient` и изолированную базу данных SQLite, проверка обычных, граничных и ошибочных сценариев, а также оценка покрытия кода (`pytest-cov`).

Документация API (Swagger UI): http://localhost:8005/docs  
OpenAPI-спецификация: http://localhost:8005/openapi.json

## Как запустить проект и тесты

1. Клонировать репозиторий и перейти в директорию лабораторной работы:

```bash
git clone [https://github.com/Kantanistka/web2026.git](https://github.com/Kantanistka/web2026.git)
cd web2026/lab5
```

2. Собрать и запустить контейнер:

```bash
docker-compose up -d --build
```

3. Запустить unit-тесты с моками:

```bash
docker-compose exec api_lab5 pytest tests/test_user_service_unit.py -v
```

4. Запустить интеграционные тесты API:

```bash
docker-compose exec api_lab5 pytest tests/test_users_api_integration.py -v
```

5. Запустить все тесты и посмотреть покрытие кода:

```bash
docker-compose exec api_lab5 pytest --cov=app --cov-report=term-missing -v
```

Открыть в браузере: http://localhost:8005/docs

## Содержимое проекта

* `app/` — слоистое приложение из четвёртой лабораторной (`routers`, `services`, `repositories`, `dependencies`, `models`, `schemas`, `config`, `database`, `exceptions`, `logging_setup`, `main.py`)
* `tests/conftest.py` — фикстуры для тестовой сессии БД и клиента `TestClient`
* `tests/test_user_service_unit.py` — unit-тесты бизнес-логики `UserService` с использованием моков репозитория
* `tests/test_users_api_integration.py` — интеграционные тесты REST API (`200`, `201`, `204`, `400`, `404`, `409`, `422`, `500`, граничные значения возраста)
* `requirements.txt` — зависимости приложения и инструменты тестирования (`pytest`, `pytest-cov`, `httpx`)
* `Dockerfile` и `docker-compose.yml` — сборка и запуск контейнера на порту `8005:8000`
* `openapi.json` — актуальная OpenAPI-спецификация API
* `screenshots/` — скриншоты прохождения unit-тестов, интеграционных тестов, отчёта покрытия и проверки API

---

**Результат:** Написаны unit-тесты с моками и интеграционные тесты API, проверены обычные, граничные и ошибочные сценарии, выполнен замер покрытия кода (97%) и сохранена документация/спецификация.