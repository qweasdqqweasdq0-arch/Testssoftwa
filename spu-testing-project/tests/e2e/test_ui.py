
"""
E2E Tests — بدون Playwright (بسبب مشكلة الإنترنت)
يختبر سيناريوهات المستخدم الكاملة عبر HTTP requests حقيقية
"""
import json
import pytest
import os
import tempfile
from app import create_app


@pytest.fixture
def app():
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    app = create_app({"TESTING": True, "DATABASE": db_path})
    yield app
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    return app.test_client()


# ── Scenario 1: الصفحة الرئيسية تحمّل ──

def test_homepage_loads(client):
    """الصفحة الرئيسية ترجع HTML صحيح"""
    res = client.get("/")
    assert res.status_code == 200
    assert b"Task Manager" in res.data
    assert b"taskForm" in res.data
    assert b"titleInput" in res.data


# ── Scenario 2: مستخدم يضيف مهمة ──

def test_user_creates_task(client):
    """مستخدم يكتب مهمة ويضغط إضافة"""
    res = client.post("/api/tasks",
        data=json.dumps({"title": "Buy groceries"}),
        content_type="application/json")
    assert res.status_code == 201
    task = res.get_json()
    assert task["title"] == "Buy groceries"
    assert task["done"] is False


# ── Scenario 3: مستخدم يشوف قائمة مهامه ──

def test_user_views_task_list(client):
    """مستخدم يفتح التطبيق ويشوف مهامه"""
    client.post("/api/tasks",
        data=json.dumps({"title": "Task 1"}),
        content_type="application/json")
    client.post("/api/tasks",
        data=json.dumps({"title": "Task 2"}),
        content_type="application/json")

    res = client.get("/api/tasks")
    tasks = res.get_json()
    assert len(tasks) == 2
    titles = [t["title"] for t in tasks]
    assert "Task 1" in titles
    assert "Task 2" in titles


# ── Scenario 4: مستخدم يكمّل مهمة ──

def test_user_completes_task(client):
    """مستخدم يضغط checkbox لإتمام المهمة"""
    task = client.post("/api/tasks",
        data=json.dumps({"title": "Read book"}),
        content_type="application/json").get_json()

    res = client.put(f"/api/tasks/{task['id']}",
        data=json.dumps({"done": True}),
        content_type="application/json")

    assert res.status_code == 200
    assert res.get_json()["done"] is True


# ── Scenario 5: مستخدم يحذف مهمة ──

def test_user_deletes_task(client):
    """مستخدم يضغط زر الحذف"""
    task = client.post("/api/tasks",
        data=json.dumps({"title": "Temporary task"}),
        content_type="application/json").get_json()

    client.delete(f"/api/tasks/{task['id']}")

    res = client.get(f"/api/tasks/{task['id']}")
    assert res.status_code == 404


# ── Scenario 6: مستخدم يشوف الإحصائيات ──

def test_user_views_stats(client):
    """لوحة الإحصائيات تعرض أرقام صحيحة"""
    t1 = client.post("/api/tasks",
        data=json.dumps({"title": "Done task"}),
        content_type="application/json").get_json()
    client.post("/api/tasks",
        data=json.dumps({"title": "Pending task"}),
        content_type="application/json")
    client.put(f"/api/tasks/{t1['id']}",
        data=json.dumps({"done": True}),
        content_type="application/json")

    stats = client.get("/api/stats").get_json()
    assert stats["total"] == 2
    assert stats["done"] == 1
    assert stats["pending"] == 1


# ── Scenario 7: مستخدم يحاول يضيف مهمة فارغة ──

def test_user_cannot_add_empty_task(client):
    """لا يمكن إضافة مهمة بعنوان فارغ"""
    res = client.post("/api/tasks",
        data=json.dumps({"title": ""}),
        content_type="application/json")
    assert res.status_code == 400
    assert "error" in res.get_json()


# ── Scenario 8: دورة حياة مهمة كاملة ──

def test_full_task_lifecycle(client):
    """إنشاء → إتمام → حذف — سيناريو كامل"""
    # إنشاء
    task = client.post("/api/tasks",
        data=json.dumps({"title": "Complete lifecycle"}),
        content_type="application/json").get_json()
    assert task["done"] is False

    # إتمام
    updated = client.put(f"/api/tasks/{task['id']}",
        data=json.dumps({"done": True}),
        content_type="application/json").get_json()
    assert updated["done"] is True
# حذف
    client.delete(f"/api/tasks/{task['id']}")
    assert client.get(f"/api/tasks/{task['id']}").status_code == 404