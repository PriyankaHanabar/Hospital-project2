import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, g, flash

app = Flask(__name__)
app.secret_key = "hospital-demo-secret"

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "db.sqlite")


def get_db():
    """Open one database connection per request."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Delete the database if it exists, then create it again."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE patients (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT NOT NULL,
            age        INTEGER NOT NULL,
            gender     TEXT NOT NULL,
            phone      TEXT NOT NULL,
            address    TEXT,
            problem    TEXT NOT NULL,
            registered TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


@app.route("/", methods=["GET", "POST"])
def index():
    db = get_db()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        age = request.form.get("age", "").strip()
        gender = request.form.get("gender", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        problem = request.form.get("problem", "").strip()

        if not (name and age.isdigit() and gender and phone and problem):
            flash("Please fill in all required fields correctly.", "danger")
        else:
            db.execute(
                """
                INSERT INTO patients (name, age, gender, phone, address, problem)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (name, int(age), gender, phone, address, problem),
            )
            db.commit()
            flash("Patient registered successfully.", "success")

        return redirect(url_for("index"))

    patients = db.execute(
        "SELECT * FROM patients ORDER BY id DESC"
    ).fetchall()
    return render_template("index.html", patients=patients)


if __name__ == "__main__":
    init_db()
    app.run(debug=False)