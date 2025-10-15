from flask import Flask, render_template, request, redirect, url_for, flash
import json, os

app = Flask(__name__)
app.secret_key = "simple_secret_key"  # required for flash()

# Absolute path (works on PythonAnywhere)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATA_FILE = os.path.join(BASE_DIR, "students.json")

# ---------- File Helpers ----------
def load_students():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_students(students):
    with open(DATA_FILE, "w") as f:
        json.dump(students, f, indent=2)

def get_next_id(students):
    max_id = 0
    for s in students:
        if s["id"] > max_id:
            max_id = s["id"]
    return max_id + 1

# ---------- CRUD Functions ----------
def add_student(name, grade, sport):
    students = load_students()
    new_student = {
        "id": get_next_id(students),
        "name": name,
        "grade": grade,
        "sport": sport
    }
    students.append(new_student)
    save_students(students)

def get_student(student_id):
    students = load_students()
    for s in students:
        if s["id"] == student_id:
            return s
    return None

def update_student(student_id, name, grade, sport):
    students = load_students()
    for s in students:
        if s["id"] == student_id:
            s["name"] = name
            s["grade"] = grade
            s["sport"] = sport
            break
    save_students(students)

def delete_student(student_id):
    students = load_students()
    new_list = []
    for s in students:
        if s["id"] != student_id:
            new_list.append(s)
    save_students(new_list)

# ---------- Routes ----------
@app.route("/")
def index():
    students = load_students()
    return render_template("index.html", students=students)

# --- CREATE ---
@app.get("/create")
def show_create_form():
    return render_template("create.html")

@app.post("/create")
def submit_create_form():
    name = request.form.get("name", "").strip()
    grade = request.form.get("grade", "").strip()
    sport = request.form.get("sport", "").strip()

    if not name or not grade.isdigit():
        flash("Please enter a valid name and numeric grade!")
        return redirect(url_for("show_create_form"))

    add_student(name, int(grade), sport)
    flash("Student added successfully!")
    return redirect(url_for("index"))

# --- EDIT ---
@app.get("/edit/<int:student_id>")
def show_edit_form(student_id):
    student = get_student(student_id)
    if student is None:
        flash("Student not found.")
        return redirect(url_for("index"))
    return render_template("edit.html", s=student)

@app.post("/edit/<int:student_id>")
def submit_edit_form(student_id):
    name = request.form.get("name", "").strip()
    grade = request.form.get("grade", "").strip()
    sport = request.form.get("sport", "").strip()

    if not name or not grade.isdigit():
        flash("Please enter valid details.")
        return redirect(url_for("show_edit_form", student_id=student_id))

    update_student(student_id, name, int(grade), sport)
    flash("Student updated successfully!")
    return redirect(url_for("index"))

# --- DELETE ---
@app.post("/delete/<int:student_id>")
def delete(student_id):
    delete_student(student_id)
    flash("Student deleted successfully!")
    return redirect(url_for("index"))

# ---------- Run ----------
if __name__ == "__main__":
    app.run(debug=True)
