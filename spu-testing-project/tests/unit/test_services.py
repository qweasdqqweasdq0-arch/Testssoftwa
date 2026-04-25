"""
Unit Tests — TaskService Business Logic
SPU Software Testing Assignment
"""
import os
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
def ctx(app):
    with app.app_context():
        yield


# ── create_task ──

class TestCreateTask:
    def test_create_valid_task(self, ctx):
        from app.services import TaskService
        task = TaskService.create_task("Buy groceries")
        assert task["id"] is not None
        assert task["title"] == "Buy groceries"
        assert task["done"] is False

    def test_create_task_with_description(self, ctx):
        from app.services import TaskService
        task = TaskService.create_task("Study", "Review chapter 5")
        assert task["description"] == "Review chapter 5"

    def test_create_task_strips_whitespace(self, ctx):
        from app.services import TaskService
        task = TaskService.create_task("  Clean room  ")
        assert task["title"] == "Clean room"

    def test_create_task_empty_title_raises(self, ctx):
        from app.services import TaskService
        with pytest.raises(ValueError, match="empty"):
            TaskService.create_task("")

    def test_create_task_whitespace_only_raises(self, ctx):
        from app.services import TaskService
        with pytest.raises(ValueError, match="empty"):
            TaskService.create_task("   ")

    def test_create_task_too_long_title_raises(self, ctx):
        from app.services import TaskService
        with pytest.raises(ValueError, match="200"):
            TaskService.create_task("x" * 201)

    def test_create_task_exactly_200_chars_ok(self, ctx):
        from app.services import TaskService
        task = TaskService.create_task("x" * 200)
        assert len(task["title"]) == 200

    def test_create_multiple_tasks(self, ctx):
        from app.services import TaskService
        TaskService.create_task("Task A")
        TaskService.create_task("Task B")
        tasks = TaskService.get_all_tasks()
        assert len(tasks) == 2


# ── get_task / get_all_tasks ──

class TestGetTask:
    def test_get_existing_task(self, ctx):
        from app.services import TaskService
        created = TaskService.create_task("Read book")
        fetched = TaskService.get_task(created["id"])
        assert fetched["id"] == created["id"]
        assert fetched["title"] == "Read book"

    def test_get_nonexistent_task_raises(self, ctx):
        from app.services import TaskService
        with pytest.raises(ValueError, match="not found"):
            TaskService.get_task(9999)

    def test_get_all_tasks_empty(self, ctx):
        from app.services import TaskService
        assert TaskService.get_all_tasks() == []

    def test_get_all_tasks_returns_all(self, ctx):
        from app.services import TaskService
        for i in range(5):
            TaskService.create_task(f"Task {i}")
        assert len(TaskService.get_all_tasks()) == 5


# ── update_task ──

class TestUpdateTask:
    def test_update_title(self, ctx):
        from app.services import TaskService
        task = TaskService.create_task("Old title")
        updated = TaskService.update_task(task["id"], title="New title")
        assert updated["title"] == "New title"

    def test_mark_task_done(self, ctx):
        from app.services import TaskService
        task = TaskService.create_task("Finish report")
        updated = TaskService.update_task(task["id"], done=True)
        assert updated["done"] is True

    def test_unmark_task_done(self, ctx):
        from app.services import TaskService
        task = TaskService.create_task("Finish report")
        TaskService.update_task(task["id"], done=True)
        updated = TaskService.update_task(task["id"], done=False)
        assert updated["done"] is False

    def test_update_nonexistent_task_raises(self, ctx):
        from app.services import TaskService
        with pytest.raises(ValueError, match="not found"):
            TaskService.update_task(9999, title="Ghost")

    def test_update_empty_title_raises(self, ctx):
        from app.services import TaskService
        task = TaskService.create_task("Valid")
        with pytest.raises(ValueError, match="empty"):
            TaskService.update_task(task["id"], title="")

    def test_update_description(self, ctx):
        from app.services import TaskService
        task = TaskService.create_task("Task")
        updated = TaskService.update_task(task["id"], description="New desc")
        assert updated["description"] == "New desc"

    def test_update_no_fields_doesnt_change(self, ctx):
        from app.services import TaskService
        task = TaskService.create_task("Stable task")
        updated = TaskService.update_task(task["id"])
        assert updated["title"] == "Stable task"


# ── delete_task ──

class TestDeleteTask:
    def test_delete_existing_task(self, ctx):
        from app.services import TaskService
        task = TaskService.create_task("To delete")
        result = TaskService.delete_task(task["id"])
        assert result is True
        assert len(TaskService.get_all_tasks()) == 0

    def test_delete_nonexistent_task_raises(self, ctx):
        from app.services import TaskService
        with pytest.raises(ValueError, match="not found"):
            TaskService.delete_task(9999)

    def test_delete_correct_task(self, ctx):
        from app.services import TaskService
        t1 = TaskService.create_task("Keep me")
        t2 = TaskService.create_task("Delete me")
        TaskService.delete_task(t2["id"])
        remaining = TaskService.get_all_tasks()
        assert len(remaining) == 1
        assert remaining[0]["id"] == t1["id"]


# ── get_stats ──

class TestGetStats:
    def test_stats_empty_db(self, ctx):
        from app.services import TaskService
        stats = TaskService.get_stats()
        assert stats == {"total": 0, "done": 0, "pending": 0}

    def test_stats_mixed_tasks(self, ctx):
        from app.services import TaskService
        t1 = TaskService.create_task("A")
        TaskService.create_task("B")
        TaskService.create_task("C")
        TaskService.update_task(t1["id"], done=True)
        stats = TaskService.get_stats()
        assert stats["total"] == 3
        assert stats["done"] == 1
        assert stats["pending"] == 2

    def test_stats_all_done(self, ctx):
        from app.services import TaskService
        for i in range(3):
            t = TaskService.create_task(f"Task {i}")
            TaskService.update_task(t["id"], done=True)
        stats = TaskService.get_stats()
        assert stats["pending"] == 0
        assert stats["done"] == 3
