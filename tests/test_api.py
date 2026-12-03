
import pytest
from app import app, db, Student


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.app_context():
        db.drop_all()
        db.create_all()

        with app.test_client() as client:
            yield client

        db.session.remove()
        db.drop_all()


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200


def test_add_student(client):
    response = client.post("/students", json={
        "name": "Arun",
        "email": "arun@gmail.com",
        "age": 21,
        "department": "IT"
    })
    assert response.status_code == 201


def test_get_students(client):
    client.post("/students", json={
        "name": "Arun",
        "email": "arun@gmail.com",
        "age": 21,
        "department": "IT"
    })

    response = client.get("/students")
    assert response.status_code == 200
    assert len(response.json) == 1


def test_invalid_email(client):
    response = client.post("/students", json={
        "name": "Arun",
        "email": "invalid-email",
        "age": 21,
        "department": "IT"
    })
    assert response.status_code == 400


def test_student_not_found(client):
    response = client.get("/students/999")
    assert response.status_code == 404


def test_update_student(client):
    client.post("/students", json={
        "name": "Arun",
        "email": "arun@gmail.com",
        "age": 21,
        "department": "IT"
    })

    response = client.put("/students/1", json={
        "name": "Arun Kumar",
        "email": "arunkumar@gmail.com",
        "age": 22,
        "department": "CSE"
    })

    assert response.status_code == 200
    assert response.json["student"]["name"] == "Arun Kumar"


def test_delete_student(client):
    client.post("/students", json={
        "name": "Arun",
        "email": "arun@gmail.com",
        "age": 21,
        "department": "IT"
    })

    response = client.delete("/students/1")
    assert response.status_code == 200
    assert response.json["message"] == "Student deleted successfully"


def test_empty_name(client):
    response = client.post("/students", json={
        "name": "",
        "email": "test@gmail.com",
        "age": 21,
        "department": "IT"
    })
    assert response.status_code == 400


def test_invalid_age(client):
    response = client.post("/students", json={
        "name": "Arun",
        "email": "arun@gmail.com",
        "age": 10,
        "department": "IT"
    })
    assert response.status_code == 400


def test_duplicate_email(client):
    student = {
        "name": "Arun",
        "email": "arun@gmail.com",
        "age": 21,
        "department": "IT"
    }

    client.post("/students", json=student)
    response = client.post("/students", json=student)

    assert response.status_code == 409
