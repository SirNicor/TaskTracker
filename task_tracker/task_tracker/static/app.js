"use strict";

const TOKEN_KEY = "task_tracker_token";
const USER_KEY = "task_tracker_user";
const PAGE_LIMIT = 50;
const STATUS_LABELS = { todo: "К выполнению", in_progress: "В работе", done: "Выполнено" };

const state = { offset: 0, total: 0, requestSeq: 0 };
const $ = (id) => document.getElementById(id);

const getToken = () => localStorage.getItem(TOKEN_KEY);
function setSession(token, user) {
  localStorage.setItem(TOKEN_KEY, token);
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}
function clearSession() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

class ApiError extends Error {
  constructor(status, message) { super(message); this.status = status; }
}
function showError(id, message) { const el = $(id); el.textContent = message; el.classList.remove("hidden"); }
function hideError(id) { $(id).classList.add("hidden"); }

function showAuth(message) {
  $("app-view").classList.add("hidden");
  $("auth-view").classList.remove("hidden");
  if (message) showError("auth-error", message); else hideError("auth-error");
}
function showApp(user) {
  $("auth-view").classList.add("hidden");
  $("app-view").classList.remove("hidden");
  $("current-username").textContent = user.username;
  hideError("app-error");
}

function detailFrom(data, status) {
  if (data && Array.isArray(data.detail)) {
    return data.detail.map((e) => e.msg || "Некорректные данные").join("; ");
  }
  if (data && typeof data.detail === "string") return data.detail;
  const fallback = {
    400: "Некорректный запрос", 401: "Требуется вход", 404: "Не найдено",
    409: "Имя пользователя уже занято", 422: "Некорректные данные",
    500: "Ошибка сервера", 503: "База данных недоступна, попробуйте позже",
  };
  return fallback[status] || "Неизвестная ошибка";
}

async function apiFetch(path, { method = "GET", body } = {}) {
  const headers = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  const token = getToken();
  if (token) headers["Authorization"] = "Bearer " + token;

  let response;
  try {
    response = await fetch(path, {
      method, headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError(0, "Сервер недоступен. Проверьте, что приложение запущено.");
  }

  if (response.status === 401 && !path.startsWith("/api/auth/")) {
    clearSession();
    showAuth("Сессия истекла или недействительна. Войдите снова.");
    throw new ApiError(401, "Требуется вход");
  }

  let data = null;
  if (response.status !== 204) {
    try { data = await response.json(); } catch { data = null; }
  }
  if (!response.ok) throw new ApiError(response.status, detailFrom(data, response.status));
  return data;
}

function actionButton(label, action, id, className) {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.textContent = label;
  btn.dataset.action = action;
  btn.dataset.id = String(id);
  if (className) btn.className = className;
  return btn;
}

function renderTask(task) {
  const item = document.createElement("div");
  item.className = "task" + (task.status === "done" ? " task-done" : "");

  const main = document.createElement("div");
  main.className = "task-main";
  const title = document.createElement("p");
  title.className = "task-title";
  title.textContent = task.title;
  main.append(title);
  if (task.description) {
    const desc = document.createElement("p");
    desc.className = "task-desc";
    desc.textContent = task.description;
    main.append(desc);
  }
  const meta = document.createElement("p");
  meta.className = "task-meta";
  meta.textContent = "Создано: " + new Date(task.created_at).toLocaleString();
  main.append(meta);

  const badge = document.createElement("span");
  badge.className = "badge badge-" + task.status;
  badge.textContent = STATUS_LABELS[task.status] || task.status;

  const actions = document.createElement("div");
  actions.className = "task-actions";
  if (task.status !== "in_progress") actions.append(actionButton("В работу", "in_progress", task.id));
  if (task.status !== "done") actions.append(actionButton("Выполнено", "done", task.id));
  if (task.status !== "todo") actions.append(actionButton("Вернуть", "todo", task.id));
  actions.append(actionButton("Удалить", "delete", task.id, "danger"));

  item.append(main, badge, actions);
  return item;
}

function renderTasks(tasks) {
  const list = $("task-list");
  list.replaceChildren();
  if (tasks.length === 0) {
    const p = document.createElement("p");
    p.className = "empty";
    p.textContent = "Задач пока нет.";
    list.append(p);
    return;
  }
  const fragment = document.createDocumentFragment();
  for (const task of tasks) fragment.append(renderTask(task));
  list.append(fragment);
}

function renderPagination(data) {
  const shown = data.tasks.length;
  $("list-info").textContent = shown
    ? `Показано ${data.offset + 1}–${data.offset + shown} из ${data.total}`
    : `Всего: ${data.total}`;
  $("prev-page").disabled = data.offset === 0;
  $("next-page").disabled = data.offset + shown >= data.total;
}

async function loadTasks() {
  const seq = ++state.requestSeq;
  const params = new URLSearchParams();
  const status = $("filter-status").value;
  const search = $("search-input").value.trim();
  if (status) params.set("status", status);
  if (search) params.set("search", search);
  params.set("limit", String(PAGE_LIMIT));
  params.set("offset", String(state.offset));

  $("list-info").textContent = "Загрузка...";
  try {
    const data = await apiFetch("/api/tasks?" + params.toString());
    if (seq !== state.requestSeq) return;
    if (data.tasks.length === 0 && data.total > 0 && state.offset > 0) {
      state.offset = Math.max(0, state.offset - PAGE_LIMIT);
      return loadTasks();
    }
    state.total = data.total;
    renderTasks(data.tasks);
    renderPagination(data);
    hideError("app-error");
  } catch (err) {
    if (seq !== state.requestSeq) return;
    $("task-list").replaceChildren();
    $("list-info").textContent = "";
    showError("app-error", err.message);
  }
}

function enterApp(user) {
  showApp(user);
  state.offset = 0;
  loadTasks();
}

async function withBusy(button, fn) {
  if (button) button.disabled = true;
  try { await fn(); } finally { if (button) button.disabled = false; }
}

function setupListeners() {
  $("login-form").addEventListener("submit", (e) => {
    e.preventDefault();
    hideError("auth-error");
    withBusy(e.submitter, async () => {
      try {
        const data = await apiFetch("/api/auth/login", {
          method: "POST",
          body: { username: $("login-username").value, password: $("login-password").value },
        });
        setSession(data.access_token, data.user);
        e.target.reset();
        enterApp(data.user);
      } catch (err) { showError("auth-error", err.message); }
    });
  });

  $("register-form").addEventListener("submit", (e) => {
    e.preventDefault();
    hideError("auth-error");
    withBusy(e.submitter, async () => {
      try {
        const data = await apiFetch("/api/auth/register", {
          method: "POST",
          body: { username: $("reg-username").value, password: $("reg-password").value },
        });
        setSession(data.access_token, data.user);
        e.target.reset();
        enterApp(data.user);
      } catch (err) { showError("auth-error", err.message); }
    });
  });

  $("logout-btn").addEventListener("click", () => {
    clearSession();
    showAuth();
  });

  $("task-form").addEventListener("submit", (e) => {
    e.preventDefault();
    hideError("app-error");
    withBusy(e.submitter, async () => {
      const description = $("task-description").value.trim();
      try {
        await apiFetch("/api/tasks", {
          method: "POST",
          body: {
            title: $("task-title").value,
            description: description || null,
            status: $("task-status").value,
          },
        });
        e.target.reset();
        state.offset = 0;
        await loadTasks();
      } catch (err) { showError("app-error", err.message); }
    });
  });

  $("task-list").addEventListener("click", async (event) => {
    const btn = event.target.closest("button[data-action]");
    if (!btn) return;
    const { action, id } = btn.dataset;
    hideError("app-error");
    try {
      if (action === "delete") {
        if (!confirm("Удалить задачу?")) return;
        await apiFetch("/api/tasks/" + id, { method: "DELETE" });
      } else {
        await apiFetch("/api/tasks/" + id, { method: "PATCH", body: { status: action } });
      }
      await loadTasks();
    } catch (err) { showError("app-error", err.message); }
  });

  let searchTimer = null;
  $("search-input").addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => { state.offset = 0; loadTasks(); }, 300);
  });
  $("filter-status").addEventListener("change", () => { state.offset = 0; loadTasks(); });

  $("prev-page").addEventListener("click", () => {
    state.offset = Math.max(0, state.offset - PAGE_LIMIT);
    loadTasks();
  });
  $("next-page").addEventListener("click", () => {
    if (state.offset + PAGE_LIMIT < state.total) {
      state.offset += PAGE_LIMIT;
      loadTasks();
    }
  });
}

async function init() {
  setupListeners();
  if (!getToken()) { showAuth(); return; }
  try {
    const user = await apiFetch("/api/me");
    localStorage.setItem(USER_KEY, JSON.stringify(user));
    enterApp(user);
  } catch (err) {
    if (err.status === 401) return;
    let user = { username: "пользователь" };
    try {
      const cached = JSON.parse(localStorage.getItem(USER_KEY));
      if (cached && cached.username) user = cached;
    } catch (e) {}
    enterApp(user);
    showError("app-error", err.message);
  }
}
init();