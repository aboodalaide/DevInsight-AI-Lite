"use strict";
function authHeaders(extra) {
  const headers = Object.assign({}, extra || {});
  const token = window.sessionStorage.getItem("devinsight_access_token");
  if (token) headers.Authorization = "Bearer " + token;
  return headers;
}

const loginForm = document.getElementById("login-form");
if (loginForm) {
  loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const error = document.getElementById("login-error");
    error.classList.add("d-none");
    try {
      const response = await fetch("/auth/login", {
        method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({username: document.getElementById("username").value.trim(), password: document.getElementById("password").value})
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Sign in failed.");
      window.sessionStorage.setItem("devinsight_access_token", data.access_token);
      window.location.href = "/";
    } catch (err) {
      error.textContent = err.message || "Unable to sign in."; error.classList.remove("d-none");
    }
  });
}

const registerForm = document.getElementById("register-form");
if (registerForm) {
  registerForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const error = document.getElementById("register-error");
    error.classList.add("d-none");
    try {
      const response = await fetch("/auth/register", {
        method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({username: document.getElementById("username").value.trim(), password: document.getElementById("password").value})
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Registration failed.");
      window.location.href = "/login";
    } catch (err) {
      error.textContent = err.message || "Unable to register."; error.classList.remove("d-none");
    }
  });
}
function showMessage(element, message, kind) {
  element.textContent = message;
  element.className = kind === "error" ? "alert alert-danger mt-3" : "alert alert-success mt-3";
}
const issueForm = document.getElementById("issue-form");
if (issueForm) {
  issueForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const errorBox = document.getElementById("form-error");
    const successBox = document.getElementById("form-success");
    errorBox.classList.add("d-none");
    successBox.classList.add("d-none");
    const payload = {
      title: document.getElementById("title").value.trim(),
      description: document.getElementById("description").value.trim(),
      priority: document.getElementById("priority").value,
      status: document.getElementById("status").value,
      assignee_id: document.getElementById("assignee_id")?.value ? Number(document.getElementById("assignee_id").value) : null
    };
    const editing = issueForm.dataset.mode === "edit";
    const endpoint = editing ? "/issues/" + issueForm.dataset.issueId : "/issues";
    const button = issueForm.querySelector('button[type="submit"]');
    button.disabled = true;
    try {
      const response = await fetch(endpoint, {
        method: editing ? "PUT" : "POST",
        headers: authHeaders({"Content-Type": "application/json", "Accept": "application/json"}),
        body: JSON.stringify(payload)
      });
      const data = response.status === 204 ? null : await response.json();
      if (!response.ok) {
        const detail = data && data.detail;
        const message = Array.isArray(detail) ? detail.map(item => item.msg).join("; ") : (detail || "The request could not be completed.");
        throw new Error(message);
      }
      showMessage(successBox, editing ? "Issue updated. Opening the saved record…" : "Issue created. Opening the saved record…", "success");
      window.setTimeout(() => { window.location.href = "/issues/" + data.id + "/view"; }, 650);
    } catch (error) {
      showMessage(errorBox, error.message || "A network error occurred. Please try again.", "error");
    } finally {
      button.disabled = false;
    }
  });
}
document.querySelectorAll(".js-status-save").forEach((button) => {
  button.addEventListener("click", async () => {
    const id = button.dataset.issueId;
    const select = document.getElementById("status-" + id);
    const message = document.getElementById("message-" + id);
    const card = button.closest(".issue-card");
    const title = card.querySelector("h2").textContent.trim();
    const description = card.querySelector(".issue-description").textContent.trim();
    const priority = card.querySelector(".badge[class*='priority-']").textContent.trim();
    const previousText = button.textContent;
    button.disabled = true;
    button.textContent = "Saving…";
    message.textContent = "";
    try {
      const response = await fetch("/issues/" + id + "/status", {
        method: "PATCH", headers: authHeaders({"Content-Type": "application/json", "Accept": "application/json"}),
        body: JSON.stringify({status: select.value})
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Status update failed.");
      message.textContent = "Saved successfully.";
      card.querySelector(".status-badge").textContent = data.status;
    } catch (error) {
      message.textContent = error.message || "Network error. Please retry.";
      select.focus();
    } finally {
      button.disabled = false;
      button.textContent = previousText;
    }
  });
});


document.querySelectorAll(".js-classify").forEach((button) => {
  button.addEventListener("click", async () => {
    const id = button.dataset.issueId;
    const output = document.getElementById("classification-result");
    output.textContent = "Classifying…";
    try {
      const response = await fetch("/issues/" + id + "/classification", {
        method: "POST", headers: authHeaders({"Accept": "application/json"})
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Classification failed.");
      output.textContent = "Suggested category: " + data.category + " (" + Math.round(data.confidence * 100) + "% confidence). Review before applying.";
    } catch (err) {
      output.textContent = err.message || "Unable to classify this issue.";
    }
  });
});

document.querySelectorAll(".js-duplicates").forEach((button) => {
  button.addEventListener("click", async () => {
    const id = button.dataset.issueId;
    const output = document.getElementById("duplicate-results");
    output.textContent = "Searching for similar issues…";
    try {
      const response = await fetch("/issues/" + id + "/duplicates", {
        headers: authHeaders({"Accept": "application/json"})
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Similarity search failed.");
      if (!data.matches.length) {
        output.textContent = "No similar issues found above the similarity threshold.";
        return;
      }
      output.innerHTML = "";
      data.matches.forEach((match) => {
        const item = document.createElement("p");
        item.className = "mb-1";
        item.textContent = "#" + match.issue_id + " — " + match.title + " (" + Math.round(match.similarity * 100) + "% similar)";
        output.appendChild(item);
      });
      const note = document.createElement("p");
      note.className = "small text-secondary mb-0";
      note.textContent = "Suggestions only; no records were merged or changed.";
      output.appendChild(note);
    } catch (err) {
      output.textContent = err.message || "Unable to find similar issues.";
    }
  });
});


const assigneeGroup = document.getElementById("assignee-group");
if (assigneeGroup) {
  (async () => {
    try {
      const profileResponse = await fetch("/auth/me", {headers: authHeaders({"Accept": "application/json"})});
      if (!profileResponse.ok) return;
      const profile = await profileResponse.json();
      if (!["Developer", "Administrator"].includes(profile.role)) return;
      const response = await fetch("/users/assignable", {headers: authHeaders({"Accept": "application/json"})});
      if (!response.ok) return;
      const users = await response.json();
      const select = document.getElementById("assignee_id");
      users.forEach((user) => {
        const option = document.createElement("option");
        option.value = String(user.id);
        option.textContent = user.username + " (#" + user.id + ")";
        if (String(user.id) === assigneeGroup.dataset.currentAssignee) option.selected = true;
        select.appendChild(option);
      });
      assigneeGroup.classList.remove("d-none");
    } catch (_error) {
      // Keep assignment controls hidden when the user is not authorized or offline.
    }
  })();
}
