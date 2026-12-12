"""Create, read, update, and delete tasks owned by the logged-in user."""

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from auth import login_required
from database import get_db

tasks_bp = Blueprint("tasks", __name__)


def get_owned_task(task_id):
    task = get_db().execute(
        "SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, g.user["id"])
    ).fetchone()
    if task is None:
        abort(404)
    return task


@tasks_bp.get("/")
@login_required
def index():
    tasks = get_db().execute(
        "SELECT * FROM tasks WHERE user_id = ? ORDER BY created_at DESC, id DESC",
        (g.user["id"],),
    ).fetchall()
    return render_template("tasks.html", tasks=tasks)


@tasks_bp.post("/tasks")
@login_required
def create():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    if not title or len(title) > 100 or len(description) > 1000:
        flash("Use a title of 1–100 characters and a description up to 1000 characters.", "error")
    else:
        db = get_db()
        db.execute(
            "INSERT INTO tasks (user_id, title, description) VALUES (?, ?, ?)",
            (g.user["id"], title, description),
        )
        db.commit()
        flash("Task created.", "success")
    return redirect(url_for("tasks.index"))


@tasks_bp.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit(task_id):
    task = get_owned_task(task_id)
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        if not title or len(title) > 100 or len(description) > 1000:
            flash("Use a title of 1–100 characters and a description up to 1000 characters.", "error")
        else:
            db = get_db()
            db.execute(
                "UPDATE tasks SET title = ?, description = ?, is_done = ? WHERE id = ? AND user_id = ?",
                (title, description, int(request.form.get("is_done") == "on"), task_id, g.user["id"]),
            )
            db.commit()
            flash("Task updated.", "success")
            return redirect(url_for("tasks.index"))
    return render_template("edit.html", task=task)


@tasks_bp.post("/tasks/<int:task_id>/delete")
@login_required
def delete(task_id):
    get_owned_task(task_id)
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, g.user["id"]))
    db.commit()
    flash("Task deleted.", "success")
    return redirect(url_for("tasks.index"))
