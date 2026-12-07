# Лабораторная работа №8: Nginx reverse proxy и безопасность

## Автор

**ФИО:** Владимирова Елизавета Константиновна

**Группа:** ЗМО-РБД1

## Описание задания

Настройка Nginx в роли reverse proxy перед FastAPI-приложением, раздача статических файлов напрямую через Nginx, подключение HTTPS с самоподписанным сертификатом, настройка CORS, разграничение прав доступа по ролям (`401` / `403`) и защита от SQL-инъекций за счёт параметризованных запросов SQLAlchemy и валидации входных данных.

Статическая страница (HTTPS): https://localhost:8448/  
Документация API (Swagger UI): https://localhost:8448/docs  
OpenAPI-спецификация: https://localhost:8448/openapi.json

## Как запустить проект

1. Клонировать репозиторий и перейти в директорию лабораторной работы:

```bash
git clone [https://github.com/Kantanistka/web2026.git](https://github.com/Kantanistka/web2026.git)
cd web2026/lab8
```

2. Сгенерировать самоподписанный сертификат (если папка `certs` пуста):

```bash
docker run --rm -v "%cd%\certs:/certs" alpine/openssl req -x509 -nodes -days 365 -newkey rsa:2048 -keyout /certs/selfsigned.key -out /certs/selfsigned.crt -subj "/C=RU/ST=Kaliningrad/L=Kaliningrad/O=Web2026/CN=localhost"
```

3. Собрать и запустить контейнеры:

```bash
docker-compose up -d --build
```

4. Проверить статус сервисов:

```bash
docker-compose ps
```

Открыть в браузере: https://localhost:8448/ и https://localhost:8448/docs

## Содержимое проекта

* `nginx/nginx.conf` — конфигурация Nginx (редирект с HTTP `80` на HTTPS `443`, SSL, раздача статики и reverse proxy на `api_lab8:8000`)
* `certs/` — самоподписанный SSL-сертификат (`selfsigned.crt`) и закрытый ключ (`selfsigned.key`)
* `static/index.html` — статическая страница, отдаваемая Nginx
* `app/main.py` — подключение `CORSMiddleware` и централизованная обработка ошибок
* `app/dependencies.py` и `app/exceptions.py` — проверка JWT-токена (`401`) и роли пользователя (`403 Forbidden`)
* `app/repositories/` — параметризованные запросы к БД через SQLAlchemy ORM
* `docker-compose.yml` — запуск сервисов `api_lab8` и `nginx_lab8` (порты `8088` и `8448`)
* `openapi.json` — актуальная OpenAPI-спецификация API
* `screenshots/` — скриншоты работы HTTPS, статики, авторизации (`401`), прав доступа (`403`), защиты от SQL-инъекций и CORS

---

**Результат:** Настроен reverse proxy на базе Nginx с HTTPS и раздачей статики, добавлены политики CORS и проверка прав доступа по ролям, обеспечена защита от SQL-инъекций.