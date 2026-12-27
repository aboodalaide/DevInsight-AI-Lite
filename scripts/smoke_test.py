"""Smoke-test a deployed DevInsight API using only Python's standard library."""
import json
import os
import urllib.error
import urllib.request
import uuid


def request(base_url, path, *, method="GET", payload=None, token=None):
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(base_url.rstrip("/") + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            content = response.read()
            return response.status, json.loads(content) if content else None
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {path} returned HTTP {exc.code}: {detail}") from exc


def main():
    base_url = os.environ.get("BASE_URL")
    if not base_url:
        raise SystemExit("Set BASE_URL to the deployed HTTPS service URL.")
    status_code, health = request(base_url, "/health")
    if status_code != 200 or health.get("database") != "connected":
        raise SystemExit(f"Health check failed: {health}")
    print("Health check: OK; database connected.")

    username = "smoke_" + uuid.uuid4().hex[:10]
    password = os.environ.get("SMOKE_TEST_PASSWORD")
    if not password or len(password) < 12:
        raise SystemExit("Set SMOKE_TEST_PASSWORD to a temporary password of at least 12 characters.")
    request(base_url, "/auth/register", method="POST", payload={"username": username, "password": password})
    _, login = request(base_url, "/auth/login", method="POST", payload={"username": username, "password": password})
    token = login["access_token"]

    _, created = request(base_url, "/issues", method="POST", token=token, payload={
        "title": "Deployment smoke test " + username,
        "description": "Temporary fictional issue used to verify the deployed API and persistent database.",
        "priority": "Low",
        "status": "Open",
    })
    issue_id = created["id"]
    _, retrieved = request(base_url, f"/issues/{issue_id}")
    if retrieved["id"] != issue_id:
        raise SystemExit("Created issue could not be retrieved.")
    print(f"Create/retrieve: OK; issue ID {issue_id}.")
    print("Save this ID, redeploy the service, then retrieve the same ID from /docs to verify Neon persistence.")


if __name__ == "__main__":
    main()
