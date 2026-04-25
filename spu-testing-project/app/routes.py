from flask import Blueprint, jsonify, request, render_template_string
from app.services import TaskService

main = Blueprint("main", __name__)

HTML = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Task Manager — SPU</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Segoe UI', sans-serif; background: #0f172a; color: #e2e8f0; min-height: 100vh; padding: 2rem; }
  h1 { color: #38bdf8; margin-bottom: 1.5rem; font-size: 1.8rem; }
  form { display: flex; gap: .5rem; margin-bottom: 2rem; }
  input { flex: 1; padding: .6rem 1rem; border-radius: 8px; border: 1px solid #334155; background: #1e293b; color: #e2e8f0; font-size: 1rem; }
  button { padding: .6rem 1.2rem; border-radius: 8px; border: none; background: #38bdf8; color: #0f172a; font-weight: 700; cursor: pointer; }
  button:hover { background: #7dd3fc; }
  .task { background: #1e293b; border-radius: 10px; padding: 1rem 1.2rem; margin-bottom: .8rem; display: flex; align-items: center; gap: 1rem; }
  .task.done span { text-decoration: line-through; color: #64748b; }
  .task span { flex: 1; }
  .del { background: #ef4444; color: white; padding: .3rem .7rem; border-radius: 6px; }
  #stats { background: #1e293b; border-radius: 10px; padding: 1rem 1.5rem; margin-bottom: 1.5rem; display: flex; gap: 2rem; }
  .stat { text-align: center; }
  .stat b { display: block; font-size: 1.6rem; color: #38bdf8; }
</style>
</head>
<body>
<h1>📋 Task Manager — SPU</h1>
<div id="stats">
  <div class="stat"><b id="total">0</b>الكل</div>
  <div class="stat"><b id="done">0</b>منجز</div>
  <div class="stat"><b id="pending">0</b>معلّق</div>
</div>
<form id="taskForm">
  <input id="titleInput" placeholder="أضف مهمة جديدة..." required />
  <button type="submit">إضافة</button>
</form>
<div id="taskList"></div>
<script>
async function load() {
  const [ts, st] = await Promise.all([fetch('/api/tasks').then(r=>r.json()), fetch('/api/stats').then(r=>r.json())]);
  document.getElementById('total').textContent = st.total;
  document.getElementById('done').textContent = st.done;
  document.getElementById('pending').textContent = st.pending;
  const list = document.getElementById('taskList');
  list.innerHTML = ts.map(t => `
    <div class="task ${t.done?'done':''}" id="t${t.id}">
      <input type="checkbox" ${t.done?'checked':''} onchange="toggle(${t.id},this.checked)"/>
      <span>${t.title}</span>
      <button class="del" onclick="del(${t.id})">حذف</button>
    </div>`).join('');
}
document.getElementById('taskForm').onsubmit = async e => {
  e.preventDefault();
  const title = document.getElementById('titleInput').value;
  await fetch('/api/tasks',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title})});
  document.getElementById('titleInput').value='';
  load();
};
async function toggle(id,done){
  await fetch(`/api/tasks/${id}`,{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({done})});
  load();
}
async function del(id){
  await fetch(`/api/tasks/${id}`,{method:'DELETE'});
  load();
}
load();
</script>
</body>
</html>"""


@main.route("/")
def index():
    return render_template_string(HTML)


@main.route("/api/tasks", methods=["GET"])
def get_tasks():
    return jsonify(TaskService.get_all_tasks())


@main.route("/api/tasks", methods=["POST"])
def create_task():
    data = request.get_json(silent=True) or {}
    try:
        task = TaskService.create_task(data.get("title", ""), data.get("description", ""))
        return jsonify(task), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@main.route("/api/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    try:
        return jsonify(TaskService.get_task(task_id))
    except ValueError as e:
        return jsonify({"error": str(e)}), 404


@main.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json(silent=True) or {}
    try:
        task = TaskService.update_task(task_id, title=data.get("title"), description=data.get("description"), done=data.get("done"))
        return jsonify(task)
    except ValueError as e:
        return jsonify({"error": str(e)}), 404


@main.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    try:
        TaskService.delete_task(task_id)
        return jsonify({"message": "Task deleted successfully"})
    except ValueError as e:
        return jsonify({"error": str(e)}), 404


@main.route("/api/stats", methods=["GET"])
def get_stats():
    return jsonify(TaskService.get_stats())


@main.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})
