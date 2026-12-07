# Мини-планировщик задач

Учебный веб-сервис для управления задачами. Демонстрирует структуру Python-проекта, REST API, работу с PostgreSQL через micro-ORM Peewee, паттерн «репозиторий» и принципы SOLID.

## Структура проекта

```
task_service/
├── app/
│   ├── __init__.py
│   ├── main.py              # Точка входа, фабрика FastAPI-приложения
│   ├── config.py             # Конфигурация (dataclass)
│   ├── database.py           # Инициализация БД, контекстный менеджер транзакций
│   ├── models/
│   │   └── task.py           # Peewee-модель Task
│   ├── schemas/
│   │   └── task.py           # Pydantic-схемы (request/response)
│   ├── repositories/
│   │   ├── base.py           # Абстрактный репозиторий (ABC)
│   │   └── task_repository.py # Реализация через Peewee
│   ├── services/
│   │   └── task_service.py   # Бизнес-логика
│   ├── api/
│   │   ├── dependencies.py   # Зависимости FastAPI
│   │   └── tasks.py          # REST-роуты
│   └── utils/
│       └── decorators.py     # Пользовательские декораторы
├── static/
│   ├── index.html            # Главная страница
│   ├── app.js                # Клиентский JavaScript
│   └── style.css             # Стили
├── db/
│   ├── init.sql              # SQL-скрипт создания схемы
│   └── seed.sql              # Тестовые данные
├── requirements.txt
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Установка и запуск (локально)

### 1. Клонировать и перейти в директорию

```bash
cd task_service
```

### 2. Создать виртуальное окружение

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или venv\Scripts\activate  # Windows
```

### 3. Установить зависимости

```bash
pip install -r requirements.txt
```

### 4. Настроить переменные окружения

```bash
cp .env.example .env
# Отредактировать .env при необходимости
```

### 5. Создать базу данных

Подключитесь к PostgreSQL и выполните:

```bash
psql -U task_user -d task_db -f db/init.sql
psql -U task_user -d task_db -f db/seed.sql  # опционально
```

### 6. Запустить приложение

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Откройте в браузере: http://localhost:8000

## Запуск через Docker

```bash
docker-compose up --build
```

Приложение будет доступно на http://localhost:8000.  
База данных автоматически инициализируется скриптами из `db/`.

## REST API Endpoints

| Метод  | URL                       | Описание                    |
|--------|---------------------------|-----------------------------|
| GET    | `/health`                 | Проверка работоспособности  |
| GET    | `/api/tasks`              | Список задач (с фильтрами)  |
| POST   | `/api/tasks`              | Создать задачу              |
| GET    | `/api/tasks/{task_id}`    | Получить задачу по ID       |
| PATCH  | `/api/tasks/{task_id}`    | Обновить задачу             |
| DELETE | `/api/tasks/{task_id}`    | Удалить задачу              |

### Query-параметры для GET /api/tasks

- `status` — фильтр по статусу: `todo`, `in_progress`, `done`
- `search` — поиск по названию и описанию

Пример:
```
GET /api/tasks?status=todo&search=тренировка
```

## Что демонстрирует проект

- **Структура проекта**: разделение на слои (api → services → repositories → models)
- **ООП**: классы, инкапсуляция, наследование
- **SOLID**: Single Responsibility, Open/Closed, Dependency Inversion
- **Паттерн «Репозиторий»**: абстракция + реализация
- **Встроенные возможности Python**:
  - `dataclasses` — конфигурация
  - `property` — database_url
  - `classmethod` — Config.from_env()
  - `contextmanager` — db_transaction()
  - `functools.wraps` — декораторы
  - `logging` — логирование
  - Декораторы — `@log_call`, `@timer`
  - Аннотации типов (`typing`)
- **REST API**: FastAPI + Pydantic
- **Micro-ORM**: Peewee
- **PostgreSQL**: SQL-скрипт для схемы
- **Фронтенд**: HTML + чистый JS + CSS (без фреймворков)
- **Docker**: простой docker-compose
