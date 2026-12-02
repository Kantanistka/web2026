# Лабораторная работа №2: REST API для CRUD операций

## Автор

**ФИО:** Владимирова Елизавета Константиновна

**Группа:** ЗМО-РБД1

## Описание задания

Проектирование и реализация REST API для сущности `User` с поддержкой операций CRUD (`GET`, `POST`, `PUT`, `DELETE`), возвратом корректных HTTP-статус-кодов, формированием OpenAPI-спецификации и запуском сервиса в Docker через `docker-compose.yml`.

Документация API (Swagger UI) доступна по адресу: http://localhost:8000/docs  
OpenAPI-спецификация: http://localhost:8000/openapi.json

## Как запустить проект

1. Клонировать репозиторий:

```bash
git clone [https://github.com/Kantanistka/web2026.git](https://github.com/Kantanistka/web2026.git)
cd lab2
```

2. Запустить контейнеры:

```bash
docker-compose up -d --build
```

Открыть в браузере: http://localhost:8000/docs

## Содержимое проекта

* `main.py` — реализация REST API на FastAPI для сущности `User`
* `requirements.txt` — зависимости Python-приложения
* `Dockerfile` — инструкция по сборке Docker-образа
* `docker-compose.yml` — описание сервиса и проброса портов (8000:8000)
* `openapi.json` — сгенерированная OpenAPI-спецификация API
* `screenshots/` — скриншоты тестирования эндпоинтов и проверки статус-кодов

---

**Результат:** Полноценный CRUD API в Docker успешно запущен, эндпоинты (`GET`, `POST`, `PUT`, `DELETE`) протестированы, проверены коды ответов (`200`, `201`, `204`, `404`), сформирована OpenAPI-спецификация.