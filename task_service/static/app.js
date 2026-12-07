/**
 * Мини-планировщик задач — фронтенд
 * Чистый JavaScript, без фреймворков.
 */

const API_BASE = "/api/tasks";

// Состояние приложения
let currentSearch = "";
let currentStatus = "";

// === Инициализация ===

document.addEventListener("DOMContentLoaded", () => {
    loadTasks();
    setupForm();
    setupFilters();
});

// === Загрузка задач ===

async function loadTasks() {
    const params = new URLSearchParams();
    if (currentSearch) params.set("search", currentSearch);
    if (currentStatus) params.set("status", currentStatus);

    const url = params.toString()
        ? `${API_BASE}?${params.toString()}`
        : API_BASE;

    try {
        const response = await fetch(url);
        const data = await response.json();
        renderTasks(data.tasks);
    } catch (error) {
        console.error("Ошибка загрузки задач:", error);
        document.getElementById("task-list").innerHTML =
            '<p class="empty">Ошибка загрузки. Попробуйте обновить страницу.</p>';
    }
}

// === Рендер списка задач ===

function renderTasks(tasks) {
    const container = document.getElementById("task-list");

    if (tasks.length === 0) {
        container.innerHTML = '<p class="empty">Нет задач. Добавьте первую!</p>';
        return;
    }

    container.innerHTML = tasks.map((task) => renderTaskItem(task)).join("");
}

function renderTaskItem(task) {
    const statusLabels = {
        todo: "К выполнению",
        in_progress: "В работе",
        done: "Выполнено",
    };

    const isDone = task.status === "done";
    const createdDate = new Date(task.created_at).toLocaleDateString("ru-RU");

    return `
        <div class="task-item ${isDone ? "done" : ""}" data-id="${task.id}">
            <div class="task-content">
                <div class="task-title">${escapeHtml(task.title)}</div>
                ${task.description ? `<div class="task-description">${escapeHtml(task.description)}</div>` : ""}
                <div class="task-meta">Создано: ${createdDate}</div>
            </div>
            <span class="status-badge ${task.status}">${statusLabels[task.status]}</span>
            <div class="task-actions">
                ${!isDone ? `<button class="btn-next-status" onclick="nextStatus(${task.id}, '${task.status}')" title="Следующий статус">▶</button>` : ""}
                <button class="btn-delete" onclick="deleteTask(${task.id})" title="Удалить">✕</button>
            </div>
        </div>
    `;
}

// === Создание задачи ===

function setupForm() {
    const form = document.getElementById("task-form");
    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        const title = document.getElementById("task-title").value.trim();
        const description = document.getElementById("task-description").value.trim();
        const status = document.getElementById("task-status").value;

        if (!title) return;

        const body = { title };
        if (description) body.description = description;
        if (status) body.status = status;

        try {
            const response = await fetch(API_BASE, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(body),
            });

            if (response.ok) {
                form.reset();
                loadTasks();
            } else {
                const error = await response.json();
                alert("Ошибка: " + JSON.stringify(error.detail));
            }
        } catch (error) {
            console.error("Ошибка создания задачи:", error);
        }
    });
}

// === Фильтры ===

function setupFilters() {
    const searchInput = document.getElementById("search-input");
    const statusFilter = document.getElementById("filter-status");

    let debounceTimer;
    searchInput.addEventListener("input", () => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            currentSearch = searchInput.value.trim();
            loadTasks();
        }, 300);
    });

    statusFilter.addEventListener("change", () => {
        currentStatus = statusFilter.value;
        loadTasks();
    });
}

// === Смена статуса ===

async function nextStatus(taskId, currentStatus) {
    const statusFlow = {
        todo: "in_progress",
        in_progress: "done",
    };

    const nextStatus = statusFlow[currentStatus];
    if (!nextStatus) return;

    try {
        const response = await fetch(`${API_BASE}/${taskId}`, {
            method: "PATCH",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ status: nextStatus }),
        });

        if (response.ok) {
            loadTasks();
        }
    } catch (error) {
        console.error("Ошибка обновления статуса:", error);
    }
}

// === Удаление задачи ===

async function deleteTask(taskId) {
    if (!confirm("Удалить задачу?")) return;

    try {
        const response = await fetch(`${API_BASE}/${taskId}`, {
            method: "DELETE",
        });

        if (response.ok) {
            loadTasks();
        }
    } catch (error) {
        console.error("Ошибка удаления задачи:", error);
    }
}

// === Утилиты ===

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}
