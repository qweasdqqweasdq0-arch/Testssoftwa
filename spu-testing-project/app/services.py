"""
Business logic layer — TaskService
Uses sqlite3 directly (no ORM dependency).
"""
from app import get_db


class TaskService:

    @staticmethod
    def _row_to_dict(row) -> dict:
        if row is None:
            return None
        return {
            "id": row["id"],
            "title": row["title"],
            "description": row["description"],
            "done": bool(row["done"]),
            "created_at": row["created_at"],
        }

    @staticmethod
    def create_task(title: str, description: str = "") -> dict:
        if not title or not title.strip():
            raise ValueError("Task title cannot be empty")
        if len(title) > 200:
            raise ValueError("Task title cannot exceed 200 characters")

        db = get_db()
        cur = db.execute(
            "INSERT INTO tasks (title, description) VALUES (?, ?)",
            (title.strip(), description.strip()),
        )
        db.commit()
        task = db.execute("SELECT * FROM tasks WHERE id = ?", (cur.lastrowid,)).fetchone()
        return TaskService._row_to_dict(task)

    @staticmethod
    def get_all_tasks() -> list:
        db = get_db()
        rows = db.execute("SELECT * FROM tasks ORDER BY created_at DESC").fetchall()
        return [TaskService._row_to_dict(r) for r in rows]

    @staticmethod
    def get_task(task_id: int) -> dict:
        db = get_db()
        row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if row is None:
            raise ValueError(f"Task with id {task_id} not found")
        return TaskService._row_to_dict(row)

    @staticmethod
    def update_task(task_id: int, title: str = None, description: str = None, done: bool = None) -> dict:
        TaskService.get_task(task_id)  # raises if not found

        db = get_db()
        if title is not None:
            if not title.strip():
                raise ValueError("Task title cannot be empty")
            db.execute("UPDATE tasks SET title = ? WHERE id = ?", (title.strip(), task_id))

        if description is not None:
            db.execute("UPDATE tasks SET description = ? WHERE id = ?", (description.strip(), task_id))

        if done is not None:
            db.execute("UPDATE tasks SET done = ? WHERE id = ?", (1 if done else 0, task_id))

        db.commit()
        return TaskService.get_task(task_id)

    @staticmethod
    def delete_task(task_id: int) -> bool:
        TaskService.get_task(task_id)  # raises if not found
        db = get_db()
        db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        db.commit()
        return True

    @staticmethod
    def get_stats() -> dict:
        db = get_db()
        total = db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        done = db.execute("SELECT COUNT(*) FROM tasks WHERE done = 1").fetchone()[0]
        return {"total": total, "done": done, "pending": total - done}
