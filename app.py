import os
import time
from flask import Flask, render_template, request
import psycopg
from psycopg.rows import dict_row

app = Flask(__name__)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://courseuser:coursepass@db:5432/coursedb"
)

def get_connection():
    # Retry briefly while PostgreSQL finishes starting.
    last_error = None
    for _ in range(15):
        try:
            return psycopg.connect(DATABASE_URL, row_factory=dict_row)
        except psycopg.OperationalError as exc:
            last_error = exc
            time.sleep(2)
    raise last_error

def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS applications (
                id SERIAL PRIMARY KEY,
                student_name VARCHAR(120) NOT NULL,
                email VARCHAR(255) NOT NULL,
                phone VARCHAR(30) NOT NULL,
                qualification VARCHAR(120) NOT NULL,
                course VARCHAR(80) NOT NULL,
                course_mode VARCHAR(20) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

@app.route("/", methods=["GET", "POST"])
def index():
    message = None
    error = None

    if request.method == "POST":
        fields = {
            "student_name": request.form.get("student_name", "").strip(),
            "email": request.form.get("email", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "qualification": request.form.get("qualification", "").strip(),
            "course": request.form.get("course", "").strip(),
            "course_mode": request.form.get("course_mode", "").strip(),
        }

        if not all(fields.values()):
            error = "Please fill in all fields."
        else:
            try:
                with get_connection() as conn:
                    conn.execute("""
                        INSERT INTO applications
                        (student_name, email, phone, qualification, course, course_mode)
                        VALUES (%(student_name)s, %(email)s, %(phone)s,
                                %(qualification)s, %(course)s, %(course_mode)s)
                    """, fields)
                message = "Your course application was submitted successfully!"
            except Exception:
                app.logger.exception("Could not save application")
                error = "Unable to save your application. Please try again."

    return render_template("index.html", message=message, error=error)

@app.route("/applications")
def applications():
    try:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM applications ORDER BY created_at DESC"
            ).fetchall()
        return render_template("applications.html", applications=rows)
    except Exception:
        app.logger.exception("Could not read applications")
        return "Database is unavailable. Please try again later.", 503

if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
