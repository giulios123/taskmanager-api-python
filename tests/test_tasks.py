"""Test per gli endpoint della Taskmanager API."""

import json

from function_app import (
    create_task,
    delete_task,
    get_task,
    list_tasks,
    update_task,
)


def _decode(response):
    return json.loads(response.get_body())


class TestCreateTask:
    def test_create_task_success(self, make_request):
        req = make_request(method="POST", body={"title": "Studiare DevOps"})
        resp = create_task(req)
        assert resp.status_code == 201
        data = _decode(resp)
        assert data["title"] == "Studiare DevOps"
        assert data["completed"] is False
        assert data["description"] is None
        assert "id" in data
        assert "created_at" in data

    def test_create_task_with_description(self, make_request):
        req = make_request(
            method="POST",
            body={"title": "Test", "description": "Una descrizione"},
        )
        resp = create_task(req)
        assert resp.status_code == 201
        data = _decode(resp)
        assert data["description"] == "Una descrizione"

    def test_create_task_missing_title(self, make_request):
        req = make_request(method="POST", body={"description": "no title"})
        resp = create_task(req)
        assert resp.status_code == 400

    def test_create_task_empty_title(self, make_request):
        req = make_request(method="POST", body={"title": "   "})
        resp = create_task(req)
        assert resp.status_code == 400

    def test_create_task_invalid_json(self, make_request):
        req = make_request(method="POST", body=None)
        resp = create_task(req)
        assert resp.status_code == 400


class TestListTasks:
    def test_list_tasks_empty(self, make_request):
        resp = list_tasks(make_request(method="GET"))
        assert resp.status_code == 200
        assert _decode(resp) == []

    def test_list_tasks_after_create(self, make_request):
        create_task(make_request(method="POST", body={"title": "Task 1"}))
        create_task(make_request(method="POST", body={"title": "Task 2"}))

        resp = list_tasks(make_request(method="GET"))
        data = _decode(resp)
        assert len(data) == 2

    def test_list_tasks_filter_completed(self, make_request):
        create_task(make_request(method="POST", body={"title": "Aperto"}))
        created = _decode(
            create_task(make_request(method="POST", body={"title": "Chiuso"}))
        )

        update_task(
            make_request(
                method="PUT",
                body={"completed": True},
                route_params={"task_id": created["id"]},
            )
        )

        only_completed = _decode(
            list_tasks(make_request(method="GET", params={"completed": "true"}))
        )
        assert len(only_completed) == 1
        assert only_completed[0]["completed"] is True

        only_open = _decode(
            list_tasks(make_request(method="GET", params={"completed": "false"}))
        )
        assert len(only_open) == 1
        assert only_open[0]["completed"] is False


class TestGetTask:
    def test_get_task_not_found(self, make_request):
        req = make_request(method="GET", route_params={"task_id": "missing"})
        resp = get_task(req)
        assert resp.status_code == 404

    def test_get_task_success(self, make_request):
        created = _decode(
            create_task(make_request(method="POST", body={"title": "Test"}))
        )
        resp = get_task(
            make_request(method="GET", route_params={"task_id": created["id"]})
        )
        assert resp.status_code == 200
        assert _decode(resp)["id"] == created["id"]


class TestUpdateTask:
    def test_update_task_completed(self, make_request):
        created = _decode(
            create_task(make_request(method="POST", body={"title": "Test"}))
        )
        resp = update_task(
            make_request(
                method="PUT",
                body={"completed": True},
                route_params={"task_id": created["id"]},
            )
        )
        assert resp.status_code == 200
        assert _decode(resp)["completed"] is True

    def test_update_task_not_found(self, make_request):
        resp = update_task(
            make_request(
                method="PUT",
                body={"title": "x"},
                route_params={"task_id": "missing"},
            )
        )
        assert resp.status_code == 404

    def test_update_task_empty_title_rejected(self, make_request):
        created = _decode(
            create_task(make_request(method="POST", body={"title": "Originale"}))
        )
        resp = update_task(
            make_request(
                method="PUT",
                body={"title": "   "},
                route_params={"task_id": created["id"]},
            )
        )
        assert resp.status_code == 400

    def test_update_task_invalid_completed_type(self, make_request):
        created = _decode(
            create_task(make_request(method="POST", body={"title": "Test"}))
        )
        resp = update_task(
            make_request(
                method="PUT",
                body={"completed": "true"},
                route_params={"task_id": created["id"]},
            )
        )
        assert resp.status_code == 400


class TestDeleteTask:
    def test_delete_task_success(self, make_request):
        created = _decode(
            create_task(make_request(method="POST", body={"title": "x"}))
        )
        resp = delete_task(
            make_request(method="DELETE", route_params={"task_id": created["id"]})
        )
        assert resp.status_code == 204

        # Verifica che sia sparito
        resp2 = get_task(
            make_request(method="GET", route_params={"task_id": created["id"]})
        )
        assert resp2.status_code == 404

    def test_delete_task_not_found(self, make_request):
        resp = delete_task(
            make_request(method="DELETE", route_params={"task_id": "missing"})
        )
        assert resp.status_code == 404
