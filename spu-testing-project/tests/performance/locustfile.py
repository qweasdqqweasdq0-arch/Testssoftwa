"""
Performance Tests — Locust
SPU Software Testing Assignment

Load tests the Task Manager API to measure throughput and response times.

Run with:
    locust -f tests/performance/locustfile.py --host=http://localhost:5000
    
Or headless:
    locust -f tests/performance/locustfile.py --host=http://localhost:5000 \
           --users 50 --spawn-rate 10 --run-time 60s --headless

Install: pip install locust
"""

import json
import random
from locust import HttpUser, task, between, events
from locust.runners import MasterRunner


# ──────────────────────────────────────────────
# User Behavior Simulation
# ──────────────────────────────────────────────

class TaskManagerUser(HttpUser):
    """
    Simulates a typical user:
    - Reads tasks frequently
    - Creates tasks occasionally
    - Marks tasks done
    - Deletes old tasks
    """
    wait_time = between(0.5, 2.0)  # Realistic wait between requests
    created_ids: list = []

    def on_start(self):
        """Called once per user when they 'log in' — seed some tasks."""
        self.created_ids = []
        for i in range(3):
            self._create_task(f"Seed task {i}")

    # ── Tasks: weight reflects real usage patterns ──

    @task(5)
    def list_tasks(self):
        """Most common action — browsing the task list."""
        self.client.get("/api/tasks", name="GET /api/tasks")

    @task(3)
    def get_stats(self):
        """Stats panel reload."""
        self.client.get("/api/stats", name="GET /api/stats")

    @task(2)
    def create_task(self):
        """User adds a new task."""
        words = ["Study", "Exercise", "Cook", "Clean", "Call", "Read", "Write", "Plan"]
        title = f"{random.choice(words)} {random.randint(1, 999)}"
        self._create_task(title)

    @task(2)
    def mark_task_done(self):
        """User checks off a task."""
        if not self.created_ids:
            return
        task_id = random.choice(self.created_ids)
        self.client.put(
            f"/api/tasks/{task_id}",
            json={"done": True},
            name="PUT /api/tasks/<id>",
        )

    @task(1)
    def get_single_task(self):
        """User clicks on a task to view details."""
        if not self.created_ids:
            return
        task_id = random.choice(self.created_ids)
        self.client.get(f"/api/tasks/{task_id}", name="GET /api/tasks/<id>")

    @task(1)
    def delete_task(self):
        """User removes a task."""
        if len(self.created_ids) < 2:
            return
        task_id = self.created_ids.pop()
        self.client.delete(f"/api/tasks/{task_id}", name="DELETE /api/tasks/<id>")

    @task(1)
    def health_check(self):
        """Health endpoint — simulates monitoring."""
        self.client.get("/health", name="GET /health")

    # ── Helper ──

    def _create_task(self, title: str):
        with self.client.post(
            "/api/tasks",
            json={"title": title},
            name="POST /api/tasks",
            catch_response=True,
        ) as res:
            if res.status_code == 201:
                task_id = res.json().get("id")
                if task_id:
                    self.created_ids.append(task_id)
            else:
                res.failure(f"Create task failed: {res.status_code}")


# ──────────────────────────────────────────────
# Heavy Read User (stress read endpoints)
# ──────────────────────────────────────────────

class ReadHeavyUser(HttpUser):
    """Simulates a read-heavy user — dashboard reloading frequently."""
    wait_time = between(0.1, 0.5)
    weight = 2

    @task(8)
    def list_tasks(self):
        self.client.get("/api/tasks", name="GET /api/tasks [read-heavy]")

    @task(4)
    def get_stats(self):
        self.client.get("/api/stats", name="GET /api/stats [read-heavy]")

    @task(1)
    def health(self):
        self.client.get("/health", name="GET /health [read-heavy]")


# ──────────────────────────────────────────────
# Events — print summary on test end
# ──────────────────────────────────────────────

@events.quitting.add_listener
def on_quitting(environment, **kw):
    stats = environment.stats
    print("\n" + "=" * 60)
    print("PERFORMANCE TEST SUMMARY")
    print("=" * 60)
    for name, entry in stats.entries.items():
        if entry.num_requests == 0:
            continue
        print(f"\n{name[1]}")
        print(f"  Requests    : {entry.num_requests}")
        print(f"  Failures    : {entry.num_failures}")
        print(f"  Avg (ms)    : {entry.avg_response_time:.1f}")
        print(f"  Min (ms)    : {entry.min_response_time:.1f}")
        print(f"  Max (ms)    : {entry.max_response_time:.1f}")
        print(f"  P50 (ms)    : {entry.get_response_time_percentile(0.5):.1f}")
        print(f"  P95 (ms)    : {entry.get_response_time_percentile(0.95):.1f}")
        print(f"  RPS         : {entry.current_rps:.2f}")
    print("=" * 60)
