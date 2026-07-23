const API_BASE = "http://127.0.0.1:8000";
const DND_MIME = "application/x.task.id";

const STATUS_COLUMNS = {
  ToDo: "listToDo",
  InProgress: "listInProgress",
  Done: "listDone",
};

const el = (id) => document.getElementById(id);

let activeFilters = { tag: "", assignee: "", overdue: false, sortAssignee: false };

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function parseTagsInput(value) {
  return value
    .split(",")
    .map((tag) => tag.trim())
    .filter(Boolean);
}

function formatDueDate(value) {
  if (!value) return "";
  return value;
}

function isPastDueDate(value) {
  if (!value) return false;
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const due = new Date(`${value}T00:00:00`);
  return due < today;
}

async function api(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });

  if (!response.ok) {
    let body = null;
    try {
      body = await response.json();
    } catch {
      // ignore parse errors
    }
    const message = body?.detail ? JSON.stringify(body.detail) : `${response.status} ${response.statusText}`;
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }

  if (response.status === 204) return null;
  return response.json();
}

function buildTasksPath() {
  const params = new URLSearchParams();
  if (activeFilters.tag) params.set("tag", activeFilters.tag);
  if (activeFilters.assignee) params.set("assignee", activeFilters.assignee);
  if (activeFilters.overdue) params.set("overdue", "true");
  if (activeFilters.sortAssignee) params.set("sort", "assignee");
  const query = params.toString();
  return query ? `/tasks?${query}` : "/tasks";
}

async function refreshAssigneeSuggestions(tag) {
  const datalist = el("assigneeOptions");
  datalist.innerHTML = "";
  const path = tag ? `/tasks/assignees?tag=${encodeURIComponent(tag)}` : "/tasks/assignees";
  try {
    const names = await api(path);
    for (const name of names) {
      const option = document.createElement("option");
      option.value = name;
      datalist.appendChild(option);
    }
  } catch {
    // suggestions are optional
  }
}

function nextStatus(status) {
  if (status === "ToDo") return "InProgress";
  if (status === "InProgress") return "Done";
  if (status === "Done") return "InProgress";
  return null;
}

function advanceLabel(status) {
  const target = nextStatus(status);
  if (!target) return null;
  if (status === "Done") return `Reopen → ${target}`;
  return `Move → ${target}`;
}

function priorityClass(priority) {
  return `priority priority${priority}`;
}

function statusClass(status) {
  return `badge badge${status}`;
}

function setCounts(counts) {
  el("countToDo").textContent = String(counts.ToDo || 0);
  el("countInProgress").textContent = String(counts.InProgress || 0);
  el("countDone").textContent = String(counts.Done || 0);
}

function clearBoard() {
  Object.values(STATUS_COLUMNS).forEach((id) => {
    el(id).innerHTML = "";
  });
}

function renderTagChips(tags) {
  if (!tags?.length) return "";
  return `<div class="tagRow">${tags
    .map((tag) => `<span class="tagChip">${escapeHtml(tag)}</span>`)
    .join("")}</div>`;
}

function renderTaskCard(task) {
  const card = document.createElement("article");
  card.className = "task";
  card.draggable = true;
  card.dataset.taskId = task.id;
  card.dataset.status = task.status;

  const label = advanceLabel(task.status);
  const assignee = task.assignee || "Unassigned";
  const dueDate = formatDueDate(task.due_date);
  const overduePill = task.is_overdue ? '<span class="overduePill">Overdue</span>' : "";

  card.innerHTML = `
    <div class="taskTop">
      <h3 class="taskTitle">${escapeHtml(task.title)}</h3>
      <span class="${statusClass(task.status)}">${escapeHtml(task.status)}</span>
    </div>
    ${task.description ? `<p class="taskDesc">${escapeHtml(task.description)}</p>` : ""}
    ${renderTagChips(task.tags)}
    <div class="taskMeta">
      <span class="${priorityClass(task.priority)}">${escapeHtml(task.priority)}</span>
      <span class="assignee">${escapeHtml(assignee)}</span>
      ${dueDate ? `<span class="dueDate">Due ${escapeHtml(dueDate)}</span>` : ""}
      ${overduePill}
    </div>
    <div class="taskActions">
      <button class="smallButton" data-action="edit">Edit</button>
      <button class="smallButton smallButtonPrimary" data-action="advance">${escapeHtml(label)}</button>
    </div>
  `;

  card.querySelector('[data-action="edit"]').addEventListener("click", () => openEditModal(task));

  card.querySelector('[data-action="advance"]').addEventListener("click", async () => {
    const target = nextStatus(task.status);
    if (!target) return;
    try {
      await api(`/tasks/${task.id}`, {
        method: "PATCH",
        body: JSON.stringify({ status: target }),
      });
      await refreshBoard();
    } catch (error) {
      alert(`Failed to update status: ${error.message}`);
    }
  });

  card.addEventListener("dragstart", (event) => {
    card.classList.add("taskDragging");
    event.dataTransfer.effectAllowed = "move";
    event.dataTransfer.setData(DND_MIME, String(task.id));
  });

  card.addEventListener("dragend", () => card.classList.remove("taskDragging"));

  return card;
}

async function refreshBoard() {
  const tasks = await api(buildTasksPath());
  clearBoard();

  const counts = { ToDo: 0, InProgress: 0, Done: 0 };
  for (const task of tasks) {
    counts[task.status] = (counts[task.status] || 0) + 1;
    el(STATUS_COLUMNS[task.status]).appendChild(renderTaskCard(task));
  }
  setCounts(counts);
}

function openModal(mode, task = null) {
  const backdrop = el("modalBackdrop");
  const title = el("modalTitle");
  const error = el("formError");

  error.textContent = "";
  el("taskForm").reset();
  el("priorityInput").value = "Medium";

  if (mode === "edit" && task) {
    title.textContent = "Edit task";
    el("taskId").value = String(task.id);
    el("titleInput").value = task.title;
    el("descriptionInput").value = task.description || "";
    el("priorityInput").value = task.priority;
    el("assigneeInput").value = task.assignee || "";
    el("dueDateInput").value = task.due_date || "";
    el("tagsInput").value = (task.tags || []).join(", ");
  } else {
    title.textContent = "Create task";
    el("taskId").value = "";
    el("dueDateInput").value = "";
    el("tagsInput").value = "";
  }

  backdrop.classList.remove("hidden");
  backdrop.setAttribute("aria-hidden", "false");
  el("titleInput").focus();
}

function closeModal() {
  const backdrop = el("modalBackdrop");
  backdrop.classList.add("hidden");
  backdrop.setAttribute("aria-hidden", "true");
}

function openEditModal(task) {
  openModal("edit", task);
}

function wireFilters() {
  el("tagFilterInput").addEventListener("change", () => {
    refreshAssigneeSuggestions(el("tagFilterInput").value.trim());
  });

  el("applyFilters").addEventListener("click", async () => {
    activeFilters = {
      tag: el("tagFilterInput").value.trim(),
      assignee: el("assigneeFilterInput").value.trim(),
      overdue: el("overdueFilterInput").checked,
      sortAssignee: el("sortAssigneeInput").checked,
    };
    try {
      await refreshAssigneeSuggestions(activeFilters.tag);
      await refreshBoard();
    } catch (error) {
      alert(`Filter failed: ${error.message}`);
    }
  });

  el("clearFilters").addEventListener("click", async () => {
    el("tagFilterInput").value = "";
    el("assigneeFilterInput").value = "";
    el("overdueFilterInput").checked = false;
    el("sortAssigneeInput").checked = false;
    el("assigneeOptions").innerHTML = "";
    activeFilters = { tag: "", assignee: "", overdue: false, sortAssignee: false };
    try {
      await refreshBoard();
    } catch (error) {
      alert(`Could not clear filters: ${error.message}`);
    }
  });
}

function wireModal() {
  el("openCreateModal").addEventListener("click", () => openModal("create"));
  el("closeModal").addEventListener("click", closeModal);
  el("cancelModal").addEventListener("click", closeModal);

  el("modalBackdrop").addEventListener("click", (event) => {
    if (event.target === el("modalBackdrop")) closeModal();
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !el("modalBackdrop").classList.contains("hidden")) {
      closeModal();
    }
  });

  el("taskForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    const error = el("formError");
    error.textContent = "";

    const assignee = el("assigneeInput").value.trim();
    const dueDate = el("dueDateInput").value;
    const description = el("descriptionInput").value.trim();
    const tags = parseTagsInput(el("tagsInput").value);
    const payload = {
      title: el("titleInput").value.trim(),
      description,
      priority: el("priorityInput").value,
      assignee,
      due_date: dueDate,
      tags,
    };

    if (!payload.title) {
      error.textContent = "Title is required.";
      return;
    }
    if (!payload.description) {
      error.textContent = "Description is required.";
      return;
    }
    if (!payload.assignee) {
      error.textContent = "Assignee is required.";
      return;
    }
    if (!payload.due_date) {
      error.textContent = "Due date is required.";
      return;
    }
    if (!payload.tags.length) {
      error.textContent = "At least one tag is required.";
      return;
    }

    const taskId = el("taskId").value;
    if (!taskId && isPastDueDate(payload.due_date)) {
      error.textContent = "Due date cannot be in the past when creating a task.";
      return;
    }

    try {
      if (taskId) {
        await api(`/tasks/${taskId}`, { method: "PATCH", body: JSON.stringify(payload) });
      } else {
        await api("/tasks", { method: "POST", body: JSON.stringify(payload) });
      }
      closeModal();
      await refreshBoard();
    } catch (submitError) {
      error.textContent = `Save failed: ${submitError.message}`;
    }
  });
}

function wireDragAndDrop() {
  document.querySelectorAll(".dropzone").forEach((zone) => {
    zone.addEventListener("dragover", (event) => {
      event.preventDefault();
      event.dataTransfer.dropEffect = "move";
      zone.classList.add("dropzoneDragOver");
    });

    zone.addEventListener("dragleave", () => zone.classList.remove("dropzoneDragOver"));

    zone.addEventListener("drop", async (event) => {
      event.preventDefault();
      zone.classList.remove("dropzoneDragOver");

      const taskId = event.dataTransfer.getData(DND_MIME);
      const targetStatus = zone.dataset.status;
      if (!taskId || !targetStatus) return;

      const card = document.querySelector(`.task[data-task-id="${CSS.escape(taskId)}"]`);
      if (card?.dataset.status === targetStatus) return;

      try {
        await api(`/tasks/${taskId}`, {
          method: "PATCH",
          body: JSON.stringify({ status: targetStatus }),
        });
      } catch (dropError) {
        alert(`Cannot move task: ${dropError.message}`);
      } finally {
        await refreshBoard();
      }
    });
  });
}

async function init() {
  wireFilters();
  wireModal();
  wireDragAndDrop();
  try {
    await refreshAssigneeSuggestions("");
    await refreshBoard();
  } catch {
    alert("Could not reach API. Start backend at http://127.0.0.1:8000 and refresh.");
  }
}

init();
