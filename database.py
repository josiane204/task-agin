"""Database layer: connection, schema creation and sample data seeding."""
import random
import sqlite3
from pathlib import Path

from security import hash_password

DB_PATH = Path(__file__).parent / "academic.db"

SCHEMA = """
CREATE TABLE users (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,          -- student ID or admin name
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('admin', 'student'))
);
CREATE TABLE students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL UNIQUE REFERENCES users(user_id) ON DELETE CASCADE,
    full_name  TEXT NOT NULL,
    major      TEXT NOT NULL,
    year_level INTEGER NOT NULL CHECK (year_level BETWEEN 1 AND 5)
);
CREATE TABLE courses (
    course_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    code         TEXT NOT NULL UNIQUE,
    name         TEXT NOT NULL,
    credit_hours INTEGER NOT NULL CHECK (credit_hours > 0)
);
CREATE TABLE enrollments (
    enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id    INTEGER NOT NULL REFERENCES students(student_id) ON DELETE CASCADE,
    course_id     INTEGER NOT NULL REFERENCES courses(course_id),
    semester      TEXT NOT NULL,
    score         REAL NOT NULL CHECK (score BETWEEN 0 AND 100),
    UNIQUE (student_id, course_id, semester)
);
"""

COURSES = [
    ("CS101", "Intro to Programming", 3), ("CS102", "Python Programming", 3),
    ("CS201", "Data Structures", 3), ("CS210", "Database Systems", 3),
    ("MA101", "Calculus I", 4), ("MA201", "Linear Algebra", 3),
    ("EN101", "Technical English", 2), ("PH101", "Physics I", 3),
]
MAJORS = ["Computer Science", "Information Systems", "Data Science"]
NAMES = [
    "Ahmed Hassan", "Sara Mahmoud", "Omar Khaled", "Nour Ibrahim", "Mona Adel", "Youssef Tarek",
    "Hana Samir", "Mostafa Ali", "Laila Fathy", "Karim Nabil", "Dina Salah", "Amr Yasser",
]
SEMESTERS = ["Fall 2025", "Spring 2026"]


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """Create the database with sample data if the file does not exist yet."""
    if DB_PATH.exists():
        return
    rng = random.Random(42)  # fixed seed -> same sample data every time
    conn = get_connection()
    conn.executescript(SCHEMA)
    conn.execute("INSERT INTO users (username, password_hash, role) VALUES (?,?,?)",
                 ("admin", hash_password("admin123"), "admin"))
    conn.executemany("INSERT INTO courses (code, name, credit_hours) VALUES (?,?,?)", COURSES)

    for i, name in enumerate(NAMES, start=1):
        sid_code = f"2026{i:04d}"                       # e.g. 20260001 = login ID
        cur = conn.execute("INSERT INTO users (username, password_hash, role) VALUES (?,?,?)",
                           (sid_code, hash_password("pass1234"), "student"))
        cur = conn.execute(
            "INSERT INTO students (user_id, full_name, major, year_level) VALUES (?,?,?,?)",
            (cur.lastrowid, name, MAJORS[i % 3], 1 + i % 3))
        student_id = cur.lastrowid
        ability = rng.uniform(58, 92)                   # each student has a base level
        for semester in SEMESTERS:
            for course_id in rng.sample(range(1, len(COURSES) + 1), 5):
                score = max(35, min(100, round(rng.gauss(ability, 8), 1)))
                conn.execute("INSERT INTO enrollments (student_id, course_id, semester, score) "
                             "VALUES (?,?,?,?)", (student_id, course_id, semester, score))
    conn.commit()
    conn.close()
