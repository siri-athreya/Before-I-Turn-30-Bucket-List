from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "before-i-turn-30-local-app"
DB_PATH = Path(__file__).with_name("bucketlist.db")

def connect_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    with connect_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'Life',
                description TEXT DEFAULT '',
                target_date TEXT DEFAULT '',
                image_url TEXT DEFAULT '',
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)

@app.route("/")
def index():
    search = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    status = request.args.get("status", "all")
    query = "SELECT * FROM goals WHERE 1=1"
    values = []
    if search:
        query += " AND (title LIKE ? OR description LIKE ?)"
        values.extend([f"%{search}%", f"%{search}%"])
    if category:
        query += " AND category = ?"
        values.append(category)
    if status == "done":
        query += " AND completed = 1"
    elif status == "todo":
        query += " AND completed = 0"
    query += " ORDER BY completed ASC, id DESC"
    with connect_db() as db:
        goals = db.execute(query, values).fetchall()
        totals = db.execute("""
            SELECT COUNT(*) AS total,
                   SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) AS done
            FROM goals
        """).fetchone()
        categories = [row["category"] for row in db.execute(
            "SELECT DISTINCT category FROM goals ORDER BY category"
        ).fetchall()]
    total = totals["total"] or 0
    done = totals["done"] or 0
    return render_template(
        "index.html", goals=goals, total=total, done=done,
        remaining=total-done, progress=round(done/total*100) if total else 0,
        categories=categories, search=search, selected_category=category,
        status=status, today=date.today().isoformat()
    )

@app.route("/add", methods=["POST"])
def add_goal():
    title = request.form.get("title", "").strip()
    if not title:
        flash("Give your dream a name first ✨", "error")
        return redirect(url_for("index"))
    with connect_db() as db:
        db.execute("""
            INSERT INTO goals (title, category, description, target_date, image_url, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            title,
            request.form.get("category", "Life"),
            request.form.get("description", "").strip(),
            request.form.get("target_date", "").strip(),
            request.form.get("image_url", "").strip(),
            date.today().isoformat()
        ))
    flash("A new little adventure has been added 💌", "success")
    return redirect(url_for("index"))

@app.route("/toggle/<int:goal_id>", methods=["POST"])
def toggle_goal(goal_id):
    with connect_db() as db:
        db.execute("UPDATE goals SET completed = CASE completed WHEN 1 THEN 0 ELSE 1 END WHERE id = ?", (goal_id,))
    return redirect(request.referrer or url_for("index"))

@app.route("/delete/<int:goal_id>", methods=["POST"])
def delete_goal(goal_id):
    with connect_db() as db:
        db.execute("DELETE FROM goals WHERE id = ?", (goal_id,))
    flash("Dream removed from the list. Your next one is waiting.", "success")
    return redirect(url_for("index"))

@app.route("/edit/<int:goal_id>", methods=["POST"])
def edit_goal(goal_id):
    title = request.form.get("title", "").strip()
    if title:
        with connect_db() as db:
            db.execute("""
                UPDATE goals SET title=?, category=?, description=?, target_date=?, image_url=?
                WHERE id=?
            """, (
                title, request.form.get("category", "Life"),
                request.form.get("description", "").strip(),
                request.form.get("target_date", "").strip(),
                request.form.get("image_url", "").strip(), goal_id
            ))
        flash("Your dream details have been updated ✨", "success")
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
