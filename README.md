# Student Management API

## Project Overview
A REST API developed using Python Flask to manage student records.

## Technologies Used
- Python
- Flask
- Flask-SQLAlchemy
- Marshmallow
- SQLite
- Pytest

## Features
- Add student
- View all students
- View student by ID
- Update student
- Delete student
- Input validation
- Duplicate email checking

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Home |
| POST | /students | Add student |
| GET | /students | View all students |
| GET | /students/ID | View student |
| PUT | /students/ID | Update student |
| DELETE | /students/ID | Delete student |

## Run Project

```bash
pip install -r requirements.txt
python app.py