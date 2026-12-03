from flask import Flask, request, jsonify
from flask_cors import CORS
from marshmallow import ValidationError
from models.student import db, Student
from models.schema import StudentSchema

app = Flask(__name__)
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///students.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

student_schema = StudentSchema()
students_schema = StudentSchema(many=True)


with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return jsonify({"message": "Student Management API is running"})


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

    return jsonify({"message": "Student deleted successfully"}), 200


if __name__ == "__main__":
    app.run(debug=True)