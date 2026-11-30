const state = { tasks: [], filter: "all", query: "" };

const THEME_KEY = "taskflow-theme";

function getPreferredTheme() {
  try {
    const saved = localStorage.getItem(THEME_KEY);
    if (saved === "light" || saved === "dark") return saved;
  } catch {
    /* localStorage indisponible */
  }
  return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

function applyTheme(theme, persist = true) {
  const next = theme === "dark" ? "dark" : "light";
  document.documentElement.dataset.theme = next;
  const toggle = document.getElementById("theme-toggle");
  if (toggle) {
    const isDark = next === "dark";
    toggle.setAttribute("aria-label", isDark ? "Passer en mode clair" : "Passer en mode sombre");
    toggle.title = isDark ? "Passer en mode clair" : "Passer en mode sombre";
    toggle.setAttribute("aria-pressed", String(isDark));
  }
  if (persist) {
    try {
      localStorage.setItem(THEME_KEY, next);
    } catch {
      /* ignore */
    }
  }
}

applyTheme(getPreferredTheme(), false);

const elements = {
  form: document.getElementById("task-form"),
  list: document.getElementById("task-list"),
  filters: document.getElementById("filters"),
  search: document.getElementById("search"),
  clearCompleted: document.getElementById("clear-completed"),
  themeToggle: document.getElementById("theme-toggle"),
  emptyState: document.getElementById("empty-state"),
  emptyMessage: document.getElementById("empty-message"),
  stats: {
    total: document.getElementById("stat-total"),
    active: document.getElementById("stat-active"),
    completed: document.getElementById("stat-completed"),
  },
  dialog: document.getElementById("edit-dialog"),
  editForm: document.getElementById("edit-form"),
  editTitle: document.getElementById("edit-title"),
  editDescription: document.getElementById("edit-description"),
  editPriority: document.getElementById("edit-priority"),
  editDueDate: document.getElementById("edit-due-date"),
  editCancel: document.getElementById("edit-cancel"),
  toast: document.getElementById("toast"),
};

const PRIORITY_LABELS = { low: "basse", medium: "moyenne", high: "haute" };
let toastTimer;

async function api(path, options = {}) {
  let response;
  try {
    response = await fetch(`/api${path}`, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
  } catch {
    // fetch lève une exception quand le serveur est injoignable (éteint, réseau coupé)
    throw new Error("Serveur injoignable. Vérifiez qu'il est bien démarré.");
  }

  let payload = null;
  try {
    payload = await response.json();
  } catch {
    /* Réponse sans corps JSON */
  }

  if (!response.ok) {
    throw new Error(payload?.error || `Erreur ${response.status}`);
  }
  return payload;
}

function showToast(message, isError = false) {
  clearTimeout(toastTimer);
  elements.toast.textContent = message;
  elements.toast.classList.toggle("is-error", isError);
  elements.toast.classList.add("is-visible");
  toastTimer = setTimeout(() => elements.toast.classList.remove("is-visible"), 2600);
}

function formatDate(value) {
  if (!value) return "";
  const [year, month, day] = value.split("-").map(Number);
  return new Intl.DateTimeFormat("fr-FR", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  }).format(new Date(year, month - 1, day));
}

function isOverdue(task) {
  if (!task.due_date || task.completed) return false;
  const today = new Date();
  const localToday = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, "0")}-${String(today.getDate()).padStart(2, "0")}`;
  return task.due_date < localToday;
}

function createBadge(text, className) {
  const badge = document.createElement("span");
  badge.className = `badge ${className}`;
  badge.textContent = text;
  return badge;
}

function createTaskElement(task) {
  const item = document.createElement("li");
  item.className = `task-item${task.completed ? " is-completed" : ""}`;
  item.dataset.id = String(task.id);

  const checkbox = document.createElement("input");
  checkbox.type = "checkbox";
  checkbox.className = "task-check";
  checkbox.checked = task.completed;
  checkbox.dataset.action = "toggle";
  checkbox.setAttribute("aria-label", `Marquer « ${task.title} » comme ${task.completed ? "en cours" : "terminée"}`);

  const body = document.createElement("div");
  body.className = "task-body";

  const title = document.createElement("p");
  title.className = "task-title";
  title.textContent = task.title;
  body.append(title);

  if (task.description) {
    const description = document.createElement("p");
    description.className = "task-description";
    description.textContent = task.description;
    body.append(description);
  }

  const meta = document.createElement("div");
  meta.className = "task-meta";
  meta.append(
    createBadge(PRIORITY_LABELS[task.priority] || task.priority, `badge-${task.priority}`)
  );
  if (task.due_date) {
    meta.append(
      createBadge(
        `📅 ${formatDate(task.due_date)}`,
        `badge-date${isOverdue(task) ? " is-overdue" : ""}`
      )
    );
  }
  body.append(meta);

  const actions = document.createElement("div");
  actions.className = "task-actions";

  const editButton = document.createElement("button");
  editButton.type = "button";
  editButton.className = "icon-btn";
  editButton.dataset.action = "edit";
  editButton.textContent = "✎";
  editButton.title = "Modifier";
  editButton.setAttribute("aria-label", `Modifier « ${task.title} »`);

  const deleteButton = document.createElement("button");
  deleteButton.type = "button";
  deleteButton.className = "icon-btn is-danger";
  deleteButton.dataset.action = "delete";
  deleteButton.textContent = "🗑";
  deleteButton.title = "Supprimer";
  deleteButton.setAttribute("aria-label", `Supprimer « ${task.title} »`);

  actions.append(editButton, deleteButton);
  item.append(checkbox, body, actions);
  return item;
}

function render(tasks, stats) {
  state.tasks = tasks;
  elements.list.replaceChildren(...tasks.map(createTaskElement));

  elements.stats.total.textContent = stats.total;
  elements.stats.active.textContent = stats.active;
  elements.stats.completed.textContent = stats.completed;

  const isEmpty = tasks.length === 0;
  elements.emptyState.hidden = !isEmpty;
  if (isEmpty) {
    elements.emptyMessage.textContent =
      state.query || state.filter !== "all"
        ? "Aucune tâche ne correspond à votre recherche."
        : "Aucune tâche pour le moment. Ajoutez-en une ci-dessus ✨";
  }
  elements.clearCompleted.disabled = stats.completed === 0;
}

async function loadTasks() {
  const params = new URLSearchParams({ filter: state.filter });
  if (state.query) params.set("q", state.query);
  try {
    const data = await api(`/tasks?${params.toString()}`);
    render(data.tasks, data.stats);
  } catch (error) {
    showToast(error.message, true);
  }
}

function openEditDialog(task) {
  elements.editForm.dataset.id = String(task.id);
  elements.editTitle.value = task.title;
  elements.editDescription.value = task.description || "";
  elements.editPriority.value = task.priority;
  elements.editDueDate.value = task.due_date || "";
  elements.dialog.showModal();
  elements.editTitle.focus();
}

async function deleteTask(id) {
  try {
    await api(`/tasks/${id}`, { method: "DELETE" });
    showToast("Tâche supprimée.");
    await loadTasks();
  } catch (error) {
    showToast(error.message, true);
  }
}

elements.form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = {
    title: document.getElementById("title").value,
    description: document.getElementById("description").value,
    priority: document.getElementById("priority").value,
    due_date: document.getElementById("due_date").value,
  };

  // Validation côté client : un titre vide ou fait uniquement d'espaces est refusé
  if (!payload.title.trim()) {
    showToast("Le titre est obligatoire.", true);
    return;
  }

  try {
    await api("/tasks", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    elements.form.reset();
    document.getElementById("priority").value = "medium";
    showToast("Tâche ajoutée.");
    await loadTasks();
  } catch (error) {
    showToast(error.message, true);
  }
});

elements.filters.addEventListener("click", (event) => {
  const button = event.target.closest("[data-filter]");
  if (!button) return;
  state.filter = button.dataset.filter;
  elements.filters.querySelectorAll(".filter").forEach((item) => {
    item.classList.toggle("is-active", item === button);
  });
  loadTasks();
});

let searchTimer;
elements.search.addEventListener("input", (event) => {
  clearTimeout(searchTimer);
  state.query = event.target.value.trim();
  searchTimer = setTimeout(loadTasks, 200);
});

elements.list.addEventListener("change", async (event) => {
  const checkbox = event.target.closest('[data-action="toggle"]');
  if (!checkbox) return;
  const id = checkbox.closest(".task-item").dataset.id;
  try {
    await api(`/tasks/${id}`, {
      method: "PUT",
      body: JSON.stringify({ completed: checkbox.checked }),
    });
    await loadTasks();
  } catch (error) {
    checkbox.checked = !checkbox.checked;
    showToast(error.message, true);
  }
});

elements.list.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const task = state.tasks.find(
    (item) => String(item.id) === button.closest(".task-item").dataset.id
  );
  if (!task) return;

  if (button.dataset.action === "edit") {
    openEditDialog(task);
  } else if (button.dataset.action === "delete" && confirm(`Supprimer « ${task.title} » ?`)) {
    deleteTask(task.id);
  }
});

elements.editCancel.addEventListener("click", () => elements.dialog.close());

elements.editForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const id = elements.editForm.dataset.id;
  const payload = {
    title: elements.editTitle.value,
    description: elements.editDescription.value,
    priority: elements.editPriority.value,
    due_date: elements.editDueDate.value,
  };

  if (!payload.title.trim()) {
    showToast("Le titre est obligatoire.", true);
    return;
  }

  try {
    await api(`/tasks/${id}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
    elements.dialog.close();
    showToast("Tâche mise à jour.");
    await loadTasks();
  } catch (error) {
    showToast(error.message, true);
  }
});

elements.themeToggle.addEventListener("click", () => {
  const current = document.documentElement.dataset.theme === "dark" ? "dark" : "light";
  applyTheme(current === "dark" ? "light" : "dark");
});

elements.clearCompleted.addEventListener("click", async () => {
  try {
    const data = await api("/tasks?filter=completed");
    const ids = data.tasks.map((task) => task.id);
    if (ids.length === 0 || !confirm(`Supprimer ${ids.length} tâche(s) terminée(s) ?`)) return;
    await Promise.all(ids.map((id) => api(`/tasks/${id}`, { method: "DELETE" })));
    showToast("Tâches terminées supprimées.");
    await loadTasks();
  } catch (error) {
    showToast(error.message, true);
  }
});

loadTasks();
