"use strict";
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
      status: document.getElementById("status").value
    };
    const editing = issueForm.dataset.mode === "edit";
    const endpoint = editing ? "/issues/" + issueForm.dataset.issueId : "/issues";
    const button = issueForm.querySelector('button[type="submit"]');
    button.disabled = true;
    try {
      const response = await fetch(endpoint, {
        method: editing ? "PUT" : "POST",
        headers: {"Content-Type": "application/json", "Accept": "application/json"},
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
      const response = await fetch("/issues/" + id, {
        method: "PUT", headers: {"Content-Type": "application/json", "Accept": "application/json"},
        body: JSON.stringify({title, description, priority, status: select.value})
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
