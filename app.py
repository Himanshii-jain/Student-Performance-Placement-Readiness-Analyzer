from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_PATH = Path(__file__).with_name("placement.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                branch TEXT NOT NULL,
                semester INTEGER NOT NULL,
                cgpa REAL NOT NULL,
                attendance REAL NOT NULL,
                coding REAL NOT NULL,
                aptitude REAL NOT NULL,
                communication REAL NOT NULL,
                dsa REAL NOT NULL,
                projects INTEGER NOT NULL,
                internship INTEGER NOT NULL,
                resume INTEGER NOT NULL,
                score REAL NOT NULL,
                status TEXT NOT NULL,
                suggestions TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

def calculate_readiness(data):
    # Each input is converted to a score out of 100, then weighted.
    score = (
        data["cgpa"] / 10 * 20 +
        data["attendance"] * 0.10 +
        data["coding"] * 0.15 +
        data["aptitude"] * 0.10 +
        data["communication"] * 0.10 +
        data["dsa"] * 0.10 +
        min(data["projects"], 4) / 4 * 15 +
        (5 if data["internship"] else 0) +
        (5 if data["resume"] else 0)
    )
    score = round(min(score, 100), 1)

    if score >= 75:
        status = "Placement Ready"
    elif score >= 50:
        status = "Almost Ready"
    else:
        status = "Needs Improvement"

    suggestions = []
    if data["cgpa"] < 7:
        suggestions.append("Work on academic consistency and strengthen core subjects.")
    if data["coding"] < 60:
        suggestions.append("Practice programming regularly and solve beginner-to-medium coding problems.")
    if data["aptitude"] < 60:
        suggestions.append("Practice quantitative aptitude, logical reasoning and verbal questions.")
    if data["communication"] < 60:
        suggestions.append("Improve communication through mock interviews and short presentations.")
    if data["dsa"] < 60:
        suggestions.append("Build DSA fundamentals: arrays, strings, searching, sorting and basic recursion.")
    if data["projects"] < 2:
        suggestions.append("Build at least two complete projects and upload clean documentation to GitHub.")
    if not data["internship"]:
        suggestions.append("Look for beginner-friendly internships, open-source work or practical experience.")
    if not data["resume"]:
        suggestions.append("Create a one-page resume with skills, projects, education and achievements.")
    if not suggestions:
        suggestions.append("Keep practicing, revise CS fundamentals and prepare for mock interviews.")
    return score, status, " ".join(suggestions)

@app.route("/")
def dashboard():
    with get_db() as conn:
        students = [dict(row) for row in conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()]
        stats = conn.execute("""
            SELECT COUNT(*) AS total,
                   ROUND(AVG(score),1) AS avg_score,
                   ROUND(AVG(cgpa),2) AS avg_cgpa,
                   ROUND(AVG(attendance),1) AS avg_attendance,
                   SUM(CASE WHEN status='Placement Ready' THEN 1 ELSE 0 END) AS ready
            FROM students
        """).fetchone()
        branch_rows = [dict(row) for row in conn.execute("""
            SELECT branch, ROUND(AVG(score),1) AS avg_score
            FROM students GROUP BY branch ORDER BY branch
        """).fetchall()]
    return render_template("dashboard.html", students=students, stats=stats, branches=branch_rows)

@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        try:
            data = {
                "name": request.form["name"].strip(),
                "branch": request.form["branch"],
                "semester": int(request.form["semester"]),
                "cgpa": float(request.form["cgpa"]),
                "attendance": float(request.form["attendance"]),
                "coding": float(request.form["coding"]),
                "aptitude": float(request.form["aptitude"]),
                "communication": float(request.form["communication"]),
                "dsa": float(request.form["dsa"]),
                "projects": int(request.form["projects"]),
                "internship": 1 if request.form.get("internship") else 0,
                "resume": 1 if request.form.get("resume") else 0
            }
            if not data["name"]:
                raise ValueError("Please enter the student's name.")
            if not (0 <= data["cgpa"] <= 10):
                raise ValueError("CGPA must be between 0 and 10.")
            for key in ["attendance", "coding", "aptitude", "communication", "dsa"]:
                if not (0 <= data[key] <= 100):
                    raise ValueError("All percentage/skill scores must be between 0 and 100.")
            if data["projects"] < 0 or data["semester"] < 1:
                raise ValueError("Please enter valid project and semester values.")

            score, status, suggestions = calculate_readiness(data)
            with get_db() as conn:
                cur = conn.execute("""
                    INSERT INTO students
                    (name, branch, semester, cgpa, attendance, coding, aptitude,
                     communication, dsa, projects, internship, resume, score, status, suggestions)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (data["name"], data["branch"], data["semester"], data["cgpa"],
                      data["attendance"], data["coding"], data["aptitude"],
                      data["communication"], data["dsa"], data["projects"],
                      data["internship"], data["resume"], score, status, suggestions))
                student_id = cur.lastrowid
            return redirect(url_for("result", student_id=student_id))
        except (ValueError, KeyError) as error:
            flash(str(error), "error")
    return render_template("add_student.html")

@app.route("/result/<int:student_id>")
def result(student_id):
    with get_db() as conn:
        student = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
    if student is None:
        flash("Student record not found.", "error")
        return redirect(url_for("dashboard"))
    return render_template("result.html", student=student)

@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    with get_db() as conn:
        conn.execute("DELETE FROM students WHERE id=?", (student_id,))
    flash("Student record deleted.", "success")
    return redirect(url_for("dashboard"))

@app.route("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
