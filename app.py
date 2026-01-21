from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import date

# ✅ app MUST be defined first
app = Flask(__name__)

def get_db():
    return sqlite3.connect("database.db")

# Create tables
conn = get_db()
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS students(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    roll TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS attendance(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    date TEXT,
    status TEXT
)
""")

conn.commit()
conn.close()

@app.route("/")
def login():
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/add_student", methods=["GET","POST"])
def add_student():
    if request.method == "POST":
        name = request.form["name"]
        roll = request.form["roll"]

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO students(name, roll) VALUES (?,?)",
            (name, roll)
        )
        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("add_student.html")

@app.route("/mark_attendance", methods=["GET","POST"])
def mark_attendance():
    conn = get_db()
    cur = conn.cursor()

    if request.method == "POST":
        student_id = request.form["student"]
        status = request.form["status"]
        today = date.today().strftime("%Y-%m-%d")

        cur.execute(
            "INSERT INTO attendance(student_id, date, status) VALUES (?,?,?)",
            (student_id, today, status)
        )
        conn.commit()
        conn.close()

        return redirect("/mark_attendance")

    students = cur.execute("SELECT * FROM students").fetchall()
    conn.close()

    return render_template("mark_attendance.html", students=students)

@app.route("/report")
def report():
    conn = get_db()
    cur = conn.cursor()

    data = cur.execute("""
        SELECT students.name, students.roll, attendance.date, attendance.status
        FROM attendance
        JOIN students ON students.id = attendance.student_id
    """).fetchall()

    conn.close()
    return render_template("report.html", data=data)

if __name__ == "__main__":
    app.run()
