
import os
from functools import wraps

from flask import (
    Flask, request, jsonify, render_template,
    redirect, url_for, session, flash
)
from flask_cors import CORS
from marshmallow import ValidationError
from werkzeug.security import generate_password_hash, check_password_hash

from models.student import db, Student, Admin
from models.schema import StudentSchema

app = Flask(__name__)
CORS(app)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "change-this-secret-before-deployment"
)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///students.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

student_schema = StudentSchema()
students_schema = StudentSchema(many=True)


def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if "admin_id" not in session:
            return redirect(url_for("login"))
        return route_function(*args, **kwargs)
    return wrapper


with app.app_context():
    db.create_all()

    admin_username = os.environ.get("ADMIN_USERNAME", "admin")

    if not Admin.query.filter_by(username=admin_username).first():
        admin = Admin(
            username=admin_username,
            password_hash=generate_password_hash(
                os.environ.get("ADMIN_PASSWORD", "Admin@12345")
            )
        )
        db.session.add(admin)
        db.session.commit()


@app.route("/")
def home():
    return jsonify({
        "message": "Student Management API is running"
    })


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        admin = Admin.query.filter_by(username=username).first()

        if admin and check_password_hash(admin.password_hash, password):
            session["admin_id"] = admin.id
            session["admin_username"] = admin.username
            return redirect(url_for("dashboard"))

        flash("Invalid username or password", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    students = Student.query.all()
    total_students = Student.query.count()

    department_counts = {
        "IT": 0,
        "CSE": 0,
        "ECE": 0
    }

    for student in students:
        department = student.department.strip().upper()

        if department in ["IT", "INFORMATION TECHNOLOGY"]:
            department_counts["IT"] += 1
        elif department == "CSE":
            department_counts["CSE"] += 1
        elif department == "ECE":
            department_counts["ECE"] += 1

    return render_template(
        "dashboard.html",
        students=students,
        total_students=total_students,
        department_counts=department_counts
    )


@app.route("/add-student", methods=["GET", "POST"])
@login_required
def add_student_page():
    if request.method == "POST":
        try:
            data = student_schema.load(request.form.to_dict())
        except ValidationError as error:
            flash(str(error.messages), "error")
            return redirect(url_for("add_student_page"))

        if Student.query.filter_by(email=data["email"]).first():
            flash("Email already exists", "error")
            return redirect(url_for("add_student_page"))

        student = Student(**data)
        db.session.add(student)
        db.session.commit()

        flash("Student added successfully", "success")
        return redirect(url_for("dashboard"))

    return render_template("add_student.html")

# EDIT STUDENT PAGE

@app.route("/edit-student/<int:student_id>", methods=["GET", "POST"])
@login_required
def edit_student_page(student_id):
    student = db.session.get(Student, student_id)

    if not student:
        return "Student not found", 404

    if request.method == "POST":
        try:
            data = student_schema.load(request.form.to_dict())
        except ValidationError as error:
            return jsonify({"errors": error.messages}), 400

        existing = Student.query.filter_by(email=data["email"]).first()

        if existing and existing.id != student_id:
            return "Email already exists", 409

        for key, value in data.items():
            setattr(student, key, value)

        db.session.commit()

        return redirect(url_for("dashboard"))

    return render_template("edit_student.html", student=student)


# DELETE STUDENT PAGE

@app.route("/delete-student/<int:student_id>", methods=["POST"])
@login_required
def delete_student_page(student_id):
    student = db.session.get(Student, student_id)

    if not student:
        return "Student not found", 404

    db.session.delete(student)
    db.session.commit()

    return redirect(url_for("dashboard"))




# STUDENT API ROUTES

@app.route("/students", methods=["POST"])
def add_student():
    try:
        data = student_schema.load(request.get_json())
    except ValidationError as error:
        return jsonify({"errors": error.messages}), 400

    if Student.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "Email already exists"}), 409

    student = Student(**data)
    db.session.add(student)
    db.session.commit()

    return jsonify({
        "message": "Student added successfully",
        "student": student.to_dict()
    }), 201


@app.route("/students", methods=["GET"])
def get_students():
    students = Student.query.all()
    return jsonify(students_schema.dump(students)), 200


@app.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    student = db.session.get(Student, student_id)

    if not student:
        return jsonify({"error": "Student not found"}), 404

    return jsonify(student.to_dict()), 200


@app.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    student = db.session.get(Student, student_id)

    if not student:
        return jsonify({"error": "Student not found"}), 404

    try:
        data = student_schema.load(request.get_json())
    except ValidationError as error:
        return jsonify({"errors": error.messages}), 400

    existing = Student.query.filter_by(email=data["email"]).first()

    if existing and existing.id != student_id:
        return jsonify({"error": "Email already exists"}), 409

    for key, value in data.items():
        setattr(student, key, value)

    db.session.commit()

    return jsonify({
        "message": "Student updated successfully",
        "student": student.to_dict()
    }), 200


@app.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    student = db.session.get(Student, student_id)

    if not student:
        return jsonify({"error": "Student not found"}), 404

    db.session.delete(student)
    db.session.commit()

    return jsonify({
        "message": "Student deleted successfully"
    }), 200


if __name__ == "__main__":
    app.run(debug=True)
