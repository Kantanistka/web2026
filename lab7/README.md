# Лабораторная работа №7: Транзакции и оптимизация запросов

## Автор

**ФИО:** Владимирова Елизавета Константиновна

**Группа:** ЗМО-РБД1

## Описание задания

Реализация атомарных транзакций с откатом (`ROLLBACK`), обработки конкурентных изменений через оптимистичную блокировку (`version`), составных индексов БД в миграциях Alembic (`ix_orders_user_status_created`, `ix_users_role_age`), устранения проблемы `N+1` с помощью `joinedload` / `selectinload`, а также профилирования и логирования медленных SQL-запросов.

Документация API (Swagger UI): http://localhost:8007/docs  
OpenAPI-спецификация: http://localhost:8007/openapi.json

## Как запустить проект

1. Клонировать репозиторий и перейти в директорию лабораторной работы:

```bash
git clone [https://github.com/Kantanistka/web2026.git](https://github.com/Kantanistka/web2026.git)
cd web2026/lab7
```

2. Собрать и запустить контейнер:

```bash
docker-compose up -d --build
```

3. Проверить применённую миграцию с индексами:

```bash
docker-compose exec api_lab7 alembic current
```

Открыть в браузере: http://localhost:8007/docs

## Содержимое проекта

* `alembic/versions/0002_transactions_version_orders_indexes.py` — миграция схемы БД: поля `balance` и `version`, таблица `orders`, составные индексы
* `app/services/order_service.py` — атомарная транзакция оформления заказа с списанием баланса и `rollback` при сбое
* `app/repositories/user_repository.py` — оптимистичная блокировка (`version == expected_version`) и загрузка связей через `joinedload`/`selectinload`
* `app/services/diagnostics_service.py` и `app/routers/diagnostics.py` — сравнение `N+1` vs оптимизированного запроса, `EXPLAIN QUERY PLAN`, отчёт по медленным запросам
* `app/query_profiler.py` — SQLAlchemy event-профайлер времени выполнения SQL-запросов (`logs/slow_queries.log`)
* `Dockerfile` и `docker-compose.yml` — запуск сервиса на порту `8007:8000`
* `openapi.json` — актуальная OpenAPI-спецификация API
* `screenshots/` — скриншоты миграций, транзакций, отката, 409 при конкурентном изменении, плана выполнения индекса и устранения N+1

---

**Результат:** Освоены транзакции и их откат, реализована оптимистичная блокировка при конкурентных изменениях, добавлены составные индексы с проверкой через `EXPLAIN QUERY PLAN`, устранена проблема `N+1` и настроено логирование медленных запросов.