# TaskTracker

Учебный многопользовательский планировщик задач: FastAPI + Peewee + PostgreSQL.
Регистрация, вход, у каждого пользователя свои задачи. Авторизация на stdlib
(PBKDF2-пароли + HMAC-токен). Схема БД создаётся SQL-скриптом.

Собственная схема токена учебная и не предназначена для production.

## Запуск локально (Windows)

    cd task_tracker
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env
    python -c "import secrets; print(secrets.token_urlsafe(48))"

Полученное значение вставьте в SECRET_KEY в файле .env, затем:

    psql -U postgres -c "CREATE DATABASE task_tracker;"
    psql -U postgres -d task_tracker -f db/init.sql
    uvicorn app.main:app --reload --port 8000

Откройте http://localhost:8000 (фронтенд) и http://localhost:8000/docs (Swagger).
Приложение стартует и без доступной БД: /health отвечает, запросы к данным -> 503.
Без валидного SECRET_KEY приложение намеренно не стартует.

## Запуск в Docker

    copy .env.example .env
    docker compose up --build

Замените SECRET_KEY в .env перед запуском.
Сброс: docker compose down -v, затем снова docker compose up --build.

## Endpoints

    GET    /health               публичный
    POST   /api/auth/register    публичный, 201 + токен
    POST   /api/auth/login       публичный
    GET    /api/me               Bearer
    GET    /api/tasks            Bearer (status, search, limit<=200, offset)
    POST   /api/tasks            Bearer, 201
    GET    /api/tasks/{id}       Bearer (чужая/нет -> 404)
    PATCH  /api/tasks/{id}       Bearer
    DELETE /api/tasks/{id}       Bearer, 204

Ошибки: 401 токен/credentials, 404 нет/чужая задача, 409 username занят,
422 валидация, 503 БД недоступна.

## Проверка изоляции

Зарегистрируйте user_a и user_b через /api/auth/register.
Создайте задачу от user_a. Под токеном user_b:
GET /api/tasks -> пустой список;
GET/PATCH/DELETE /api/tasks/{id задачи A} -> 404.
Без токена -> 401.