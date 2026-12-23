import os
import time

import psycopg2
from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)
DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://appuser:apppass@db:5432/appdb"
)

PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>DevOps Notes App</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 40px; background: #f6f7fb; }
    main { max-width: 720px; margin: auto; background: white; padding: 28px;
           border-radius: 12px; box-shadow: 0 2px 12px rgba(0,0,0,.08); }
    input { padding: 10px; width: 70%; }
    button { padding: 10px 18px; cursor: pointer; }
    li { margin: 8px 0; }
  </style>
</head>
<body>
<main>
  <h1>DevOps Notes App</h1>
  <p id="status">Application is running and connected to the database.</p>
  <form action="/add" method="post">
    <input id="note-input" name="note" placeholder="Write a note" required>
    <button id="add-note" type="submit">Add Note</button>
  </form>
  <h2>Saved Notes</h2>
  <ul id="notes">
    {% for note in notes %}
      <li class="note">{{ note }}</li>
    {% else %}
      <li>No notes yet.</li>
    {% endfor %}
  </ul>
</main>
</body>
</html>
"""


def get_connection():
    last_error = None
    for _ in range(30):
        try:
            return psycopg2.connect(DATABASE_URL)
        except psycopg2.OperationalError as error:
            last_error = error
            time.sleep(2)
    raise last_error


def init_db():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "CREATE TABLE IF NOT EXISTS notes "
                "(id SERIAL PRIMARY KEY, text TEXT NOT NULL, "
                "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
            )


@app.route("/")
def index():
    init_db()
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT text FROM notes ORDER BY id DESC")
            notes = [row[0] for row in cur.fetchall()]
    return render_template_string(PAGE, notes=notes)


@app.route("/add", methods=["POST"])
def add_note():
    note = request.form.get("note", "").strip()
    if note:
        init_db()
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO notes (text) VALUES (%s)", (note,))
    return redirect(url_for("index"))


@app.route("/health")
def health():
    init_db()
    return {"status": "ok", "database": "connected"}


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
