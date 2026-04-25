"""
Integration Tests — API Endpoints + Database
SPU Software Testing Assignment
"""
import os
import json
import tempfile
import pytest
from app import create_app


@pytest.fixture
def app():
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    app = create_app({
        "TESTING": True,
        "DATABASE": db_path,
    })
    yield app
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    return app.test_client()


def post_task(client, title, description=""):
    return client.post(
        "/api/tasks",
        data=json.dumps({"title": title, "description": description}),
        content_type="application/json",
    )


class TestHealth:
    def test_health_endpoint(self, client):
        res = client.get("/health")
        assert res.status_code == 200
        assert res.get_json()["status"] == "ok"


class TestGetTasks:
    def test_get_empty_tasks(self, client):
        res = client.get("/api/tasks")
        assert res.status_code == 200
        assert res.get_json() == []

    def test_get_tasks_returns_all(self, client):
        post_task(client, "Task 1")
        post_task(client, "Task 2")
        res = client.get("/api/tasks")
        assert len(res.get_json()) == 2

    def test_get_task_structure(self, client):
        post_task(client, "Structured task", "Some desc")
        task = client.get("/api/tasks").get_json()[0]
        for field in ("id", "title", "description", "done", "created_at"):
            assert field in task


class TestCreateTask:
    def test_create_task_returns_201(self, client):
        res = post_task(client, "New task")
        assert res.status_code == 201

    def test_create_task_returns_data(self, client):
        res = post_task(client, "My task", "My description")
        data = res.get_json()
        assert data["title"] == "My task"
        assert data["description"] == "My description"
        assert data["done"] is False

    def test_create_task_empty_title_returns_400(self, client):
        res = post_task(client, "")
        assert res.status_code == 400
        assert "error" in res.get_json()

    def test_create_task_missing_title_returns_400(self, client):
        res = client.post("/api/tasks", data=json.dumps({}), content_type="application/json")
        assert res.status_code == 400

    def test_create_task_persists(self, client):
        post_task(client, "Persistent task")
        tasks = client.get("/api/tasks").get_json()
        assert any(t["title"] == "Persistent task" for t in tasks)


class TestGetSingleTask:
    def test_get_single_task(self, client):
        created = post_task(client, "Single").get_json()
        res = client.get(f"/api/tasks/{created['id']}")
        assert res.status_code == 200
        assert res.get_json()["title"] == "Single"

    def test_get_nonexistent_task_returns_404(self, client):
        res = client.get("/api/tasks/9999")
        assert res.status_code == 404


class TestUpdateTask:
    def test_mark_task_done(self, client):
        task = post_task(client, "Complete me").get_json()
        res = client.put(f"/api/tasks/{task['id']}", data=json.dumps({"done": True}), content_type="application/json")
        assert res.status_code == 200
        assert res.get_json()["done"] is True

    def test_update_task_title(self, client):
        task = post_task(client, "Old").get_json()
        res = client.put(f"/api/tasks/{task['id']}", data=json.dumps({"title": "New"}), content_type="application/json")
        assert res.get_json()["title"] == "New"

    def test_update_nonexistent_task_returns_404(self, client):
        res = client.put("/api/tasks/9999", data=json.dumps({"done": True}), content_type="application/json")
        assert res.status_code == 404

    def test_full_update_workflow(self, client):
        task = post_task(client, "Buy milk").get_json()
        client.put(f"/api/tasks/{task['id']}", data=json.dumps({"done": True, "title": "Bought milk"}), content_type="application/json")
        fetched = client.get(f"/api/tasks/{task['id']}").get_json()
        assert fetched["done"] is True
        assert fetched["title"] == "Bought milk"


class TestDeleteTask:
    def test_delete_task(self, client):
        task = post_task(client, "To delete").get_json()
        res = client.delete(f"/api/tasks/{task['id']}")
        assert res.status_code == 200

    def test_deleted_task_not_found(self, client):
        task = post_task(client, "Ephemeral").get_json()
        client.delete(f"/api/tasks/{task['id']}")
        res = client.get(f"/api/tasks/{task['id']}")
        assert res.status_code == 404

    def test_delete_nonexistent_returns_404(self, client):
        res = client.delete("/api/tasks/9999")
        assert res.status_code == 404

    def test_delete_only_target_task(self, client):
        t1 = post_task(client, "Keep").get_json()
        t2 = post_task(client, "Remove").get_json()
        client.delete(f"/api/tasks/{t2['id']}")
        tasks = client.get("/api/tasks").get_json()
        assert len(tasks) == 1
        assert tasks[0]["id"] == t1["id"]


class TestStats:
    def test_stats_empty(self, client):
        res = client.get("/api/stats")
        assert res.status_code == 200
        assert res.get_json() == {"total": 0, "done": 0, "pending": 0}

    def test_stats_after_operations(self, client):
        t1 = post_task(client, "Task 1").get_json()
        post_task(client, "Task 2")
        client.put(f"/api/tasks/{t1['id']}", data=json.dumps({"done": True}), content_type="application/json")
        stats = client.get("/api/stats").get_json()
        assert stats["total"] == 2
        assert stats["done"] == 1
        assert stats["pending"] == 1
