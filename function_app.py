"""
Taskmanager API
Una piccola API REST in Azure Functions Python che gestisce task in memoria.
Pensata per il corso DevOps & Azure, evolverà lab dopo lab.
"""

import json
import logging
import uuid
from datetime import UTC, datetime
from threading import RLock
from typing import Any

import azure.functions as func

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

# Storage in-memory thread-safe. Per il corso basta cosi.
# In un caso reale: Cosmos DB, Table Storage, SQL, ecc.
_tasks: dict[str, dict[str, Any]] = {}
_lock = RLock()


def _serialize_task(task: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": task["id"],
        "title": task["title"],
        "description": task.get("description"),
        "completed": task["completed"],
        "created_at": task["created_at"].isoformat(),
        "updated_at": task["updated_at"].isoformat(),
    }


def _json_response(body: Any, status: int = 200) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps(body, default=str),
        status_code=status,
        mimetype="application/json",
    )


def _error(message: str, status: int) -> func.HttpResponse:
    return _json_response({"error": message}, status)


@app.route(route="tasks", methods=["POST"])
def create_task(req: func.HttpRequest) -> func.HttpResponse:
    """Crea un nuovo task. Body JSON: { "title": str, "description": str? }"""
    logging.info("create_task invoked")

    try:
        body = req.get_json()
    except ValueError:
        return _error("Body JSON non valido", 400)

    if not isinstance(body, dict):
        return _error("Body JSON non valido", 400)

    raw_title = body.get("title")
    title = raw_title.strip() if isinstance(raw_title, str) else ""
    if not title:
        return _error("Il campo 'title' e' obbligatorio", 400)

    raw_description = body.get("description")
    description = raw_description.strip() if isinstance(raw_description, str) else None

    now = datetime.now(UTC)
    task = {
        "id": str(uuid.uuid4()),
        "title": title,
        "description": description,
        "completed": False,
        "created_at": now,
        "updated_at": now,
    }

    with _lock:
        _tasks[task["id"]] = task

    return _json_response(_serialize_task(task), 201)


@app.route(route="tasks", methods=["GET"])
def list_tasks(req: func.HttpRequest) -> func.HttpResponse:
    """Lista i task. Query string: ?completed=true|false (opzionale)."""
    logging.info("list_tasks invoked")

    completed_filter = req.params.get("completed")

    with _lock:
        items = list(_tasks.values())

    if completed_filter is not None:
        wants_completed = completed_filter.lower() == "true"
        items = [t for t in items if t["completed"] == wants_completed]

    items.sort(key=lambda t: t["created_at"], reverse=True)
    return _json_response([_serialize_task(t) for t in items])


@app.route(route="tasks/{task_id}", methods=["GET"])
def get_task(req: func.HttpRequest) -> func.HttpResponse:
    """Recupera un task per id."""
    task_id = req.route_params.get("task_id", "")
    with _lock:
        task = _tasks.get(task_id)
    if task is None:
        return _error("Task non trovato", 404)
    return _json_response(_serialize_task(task))


@app.route(route="tasks/{task_id}", methods=["PUT"])
def update_task(req: func.HttpRequest) -> func.HttpResponse:
    """Aggiorna un task. Tutti i campi sono opzionali."""
    task_id = req.route_params.get("task_id", "")

    try:
        body = req.get_json()
    except ValueError:
        return _error("Body JSON non valido", 400)

    if not isinstance(body, dict):
        return _error("Body JSON non valido", 400)

    with _lock:
        task = _tasks.get(task_id)
        if task is None:
            return _error("Task non trovato", 404)

        if "title" in body:
            raw_title = body["title"]
            new_title = raw_title.strip() if isinstance(raw_title, str) else ""
            if not new_title:
                return _error("Il campo 'title' non puo' essere vuoto", 400)
            task["title"] = new_title

        if "description" in body:
            raw_description = body["description"]
            task["description"] = (
                raw_description.strip() if isinstance(raw_description, str) else None
            )

        if "completed" in body:
            if not isinstance(body["completed"], bool):
                return _error("Il campo 'completed' deve essere boolean", 400)
            task["completed"] = body["completed"]

        task["updated_at"] = datetime.now(UTC)
        return _json_response(_serialize_task(task))


@app.route(route="tasks/{task_id}", methods=["DELETE"])
def delete_task(req: func.HttpRequest) -> func.HttpResponse:
    """Elimina un task per id."""
    task_id = req.route_params.get("task_id", "")
    with _lock:
        if task_id not in _tasks:
            return _error("Task non trovato", 404)
        del _tasks[task_id]
    return func.HttpResponse(status_code=204)
