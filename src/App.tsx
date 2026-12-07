export default function App() {
  return (
    <div className="min-h-screen bg-gray-50 py-10 px-4">
      <div className="max-w-2xl mx-auto">
        <h1 className="text-3xl font-bold text-center text-gray-800 mb-6">
          📋 Мини-планировщик задач
        </h1>
        <p className="text-center text-gray-500 mb-8">
          Учебный Python-проект: FastAPI + Peewee + PostgreSQL
        </p>

        {/* Форма добавления */}
        <div className="bg-white rounded-lg shadow p-4 mb-4">
          <div className="flex flex-wrap gap-2">
            <input
              type="text"
              placeholder="Название задачи"
              className="flex-1 min-w-[150px] px-3 py-2 border border-gray-300 rounded-md text-sm"
            />
            <input
              type="text"
              placeholder="Описание (необязательно)"
              className="flex-1 min-w-[150px] px-3 py-2 border border-gray-300 rounded-md text-sm"
            />
            <select className="px-3 py-2 border border-gray-300 rounded-md text-sm">
              <option value="todo">К выполнению</option>
              <option value="in_progress">В работе</option>
              <option value="done">Выполнено</option>
            </select>
            <button className="px-4 py-2 bg-blue-500 text-white rounded-md text-sm font-medium hover:bg-blue-600 transition">
              Добавить
            </button>
          </div>
        </div>

        {/* Фильтры */}
        <div className="flex gap-2 mb-4">
          <input
            type="text"
            placeholder="Поиск..."
            className="flex-1 px-3 py-2 border border-gray-300 rounded-md text-sm"
          />
          <select className="px-3 py-2 border border-gray-300 rounded-md text-sm">
            <option value="">Все статусы</option>
            <option value="todo">К выполнению</option>
            <option value="in_progress">В работе</option>
            <option value="done">Выполнено</option>
          </select>
        </div>

        {/* Список задач — демо */}
        <div className="space-y-3">
          <DemoTask
            id={1}
            title="Подготовить проект"
            description="Сделать учебный сервис на Python"
            status="todo"
            date="2024-01-15"
          />
          <DemoTask
            id={2}
            title="Прочитать лекцию"
            description="Повторить тему по базам данных"
            status="in_progress"
            date="2024-01-14"
          />
          <DemoTask
            id={3}
            title="Написать тесты"
            description="Покрыть основные эндпоинты"
            status="done"
            date="2024-01-13"
          />
        </div>

        {/* Информация о проекте */}
        <div className="mt-8 bg-white rounded-lg shadow p-5">
          <h2 className="text-lg font-semibold text-gray-800 mb-3">
            📁 Структура проекта
          </h2>
          <pre className="text-xs text-gray-600 bg-gray-50 p-3 rounded overflow-x-auto">
{`task_service/
├── app/
│   ├── main.py              # FastAPI приложение
│   ├── config.py             # Конфигурация (dataclass)
│   ├── database.py           # БД + контекстный менеджер
│   ├── models/task.py        # Peewee-модель
│   ├── schemas/task.py       # Pydantic-схемы
│   ├── repositories/
│   │   ├── base.py           # Абстрактный репозиторий
│   │   └── task_repository.py # Реализация Peewee
│   ├── services/
│   │   └── task_service.py   # Бизнес-логика
│   ├── api/
│   │   ├── dependencies.py   # Зависимости
│   │   └── tasks.py          # REST-роуты
│   └── utils/
│       └── decorators.py     # Декораторы
├── static/                   # Фронтенд (HTML/JS/CSS)
├── db/
│   ├── init.sql              # Схема БД
│   └── seed.sql              # Тестовые данные
├── requirements.txt
├── Dockerfile
└── docker-compose.yml`}
          </pre>

          <h2 className="text-lg font-semibold text-gray-800 mt-4 mb-3">
            🚀 Быстрый запуск
          </h2>
          <pre className="text-xs text-gray-600 bg-gray-50 p-3 rounded overflow-x-auto">
{`# Локально:
cd task_service
pip install -r requirements.txt
uvicorn app.main:app --reload

# Docker:
cd task_service
docker-compose up --build`}
          </pre>

          <h2 className="text-lg font-semibold text-gray-800 mt-4 mb-3">
            🔌 API Endpoints
          </h2>
          <div className="text-sm text-gray-600 space-y-1">
            <p><code className="bg-gray-100 px-1 rounded">GET /health</code> — проверка статуса</p>
            <p><code className="bg-gray-100 px-1 rounded">GET /api/tasks</code> — список задач</p>
            <p><code className="bg-gray-100 px-1 rounded">POST /api/tasks</code> — создать задачу</p>
            <p><code className="bg-gray-100 px-1 rounded">GET /api/tasks/:id</code> — получить задачу</p>
            <p><code className="bg-gray-100 px-1 rounded">PATCH /api/tasks/:id</code> — обновить</p>
            <p><code className="bg-gray-100 px-1 rounded">DELETE /api/tasks/:id</code> — удалить</p>
          </div>
        </div>
      </div>
    </div>
  );
}

function DemoTask({ id, title, description, status, date }: {
  id: number;
  title: string;
  description: string;
  status: string;
  date: string;
}) {
  const statusConfig: Record<string, { label: string; bg: string; text: string }> = {
    todo: { label: "К выполнению", bg: "bg-yellow-100", text: "text-yellow-800" },
    in_progress: { label: "В работе", bg: "bg-blue-100", text: "text-blue-800" },
    done: { label: "Выполнено", bg: "bg-green-100", text: "text-green-800" },
  };

  const cfg = statusConfig[status];
  const isDone = status === "done";

  return (
    <div className={`bg-white rounded-lg shadow p-4 flex items-center gap-3 ${isDone ? "opacity-60" : ""}`}>
      <div className="flex-1">
        <p className={`font-medium text-sm ${isDone ? "line-through text-gray-400" : "text-gray-800"}`}>
          {title}
        </p>
        {description && <p className="text-xs text-gray-500 mt-0.5">{description}</p>}
        <p className="text-xs text-gray-400 mt-1">Создано: {date}</p>
      </div>
      <span className={`px-2 py-1 rounded-full text-xs font-medium ${cfg.bg} ${cfg.text}`}>
        {cfg.label}
      </span>
      <div className="flex gap-1">
        {!isDone && (
          <button className="px-2 py-1 text-xs border border-green-500 text-green-600 rounded hover:bg-green-500 hover:text-white transition">
            ▶
          </button>
        )}
        <button className="px-2 py-1 text-xs border border-red-400 text-red-500 rounded hover:bg-red-500 hover:text-white transition">
          ✕
        </button>
      </div>
    </div>
  );
}
