
import sqlite3
import json
import hashlib
import secrets
import hmac
import re

from datetime import datetime


DB_NAME = "misconception_finder.db"

# Password hashing configuration
HASH_NAME = "sha256"
ITERATIONS = 310000


# ==================================================
# DATABASE CONNECTION
# ==================================================

def get_connection():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    return connection


# ==================================================
# DATABASE INITIALIZATION AND MIGRATION
# ==================================================

def initialize_database():

    connection = get_connection()
    cursor = connection.cursor()

    # Student accounts
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # Evaluation records
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            explanation TEXT NOT NULL,
            follow_up_answer TEXT,
            initial_result TEXT,
            result TEXT NOT NULL,
            created_at TEXT NOT NULL,
            follow_up_history TEXT,
            student_id INTEGER,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)

    # Upgrade existing database without deleting old records
    cursor.execute("PRAGMA table_info(evaluations)")
    columns = [column["name"] for column in cursor.fetchall()]

    if "initial_result" not in columns:
        cursor.execute(
            "ALTER TABLE evaluations ADD COLUMN initial_result TEXT"
        )

    if "follow_up_history" not in columns:
        cursor.execute(
            "ALTER TABLE evaluations ADD COLUMN follow_up_history TEXT"
        )

    if "student_id" not in columns:
        cursor.execute(
            "ALTER TABLE evaluations ADD COLUMN student_id INTEGER"
        )

    connection.commit()
    connection.close()


# ==================================================
# PASSWORD HASHING
# ==================================================

def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        HASH_NAME,
        password.encode("utf-8"),
        bytes.fromhex(salt),
        ITERATIONS
    ).hex()

    return password_hash, salt


# ==================================================
# STUDENT REGISTRATION
# ==================================================

def register_student(name, email, password):

    name = name.strip()
    email = email.strip().lower()

    if not name:
        return False, "Please enter your name."

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return False, "Please enter a valid email address."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    password_hash, salt = hash_password(password)

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            INSERT INTO students
            (name, email, password_hash, salt, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            name,
            email,
            password_hash,
            salt,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        connection.commit()

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:

        return False, "An account with this email already exists."

    finally:
        connection.close()


# ==================================================
# STUDENT LOGIN
# ==================================================

def login_student(email, password):

    email = email.strip().lower()

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, name, email, password_hash, salt
        FROM students
        WHERE email = ?
    """, (email,))

    student = cursor.fetchone()
    connection.close()

    if not student:
        return None

    entered_hash, _ = hash_password(password, student["salt"])

    if not hmac.compare_digest(
        entered_hash,
        student["password_hash"]
    ):
        return None

    return {
        "id": student["id"],
        "name": student["name"],
        "email": student["email"]
    }


# ==================================================
# GET STUDENT DETAILS
# ==================================================

def get_student_by_id(student_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, name, email
        FROM students
        WHERE id = ?
    """, (student_id,))

    student = cursor.fetchone()
    connection.close()

    if not student:
        return None

    return dict(student)


# ==================================================
# SAVE INITIAL EVALUATION
# ==================================================

def save_evaluation(topic, explanation, result, student_id):

    connection = get_connection()
    cursor = connection.cursor()

    result_json = json.dumps(result)

    cursor.execute("""
        INSERT INTO evaluations
        (
            topic,
            explanation,
            initial_result,
            result,
            created_at,
            follow_up_history,
            student_id
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        topic,
        explanation,
        result_json,
        result_json,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        json.dumps([]),
        student_id
    ))

    evaluation_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return evaluation_id


# ==================================================
# UPDATE FOLLOW-UP EVALUATION
# ==================================================

def update_evaluation(
    evaluation_id,
    follow_up_history,
    result,
    student_id
):

    connection = get_connection()
    cursor = connection.cursor()

    latest_answer = (
        follow_up_history[-1]["answer"]
        if follow_up_history else None
    )

    cursor.execute("""
        UPDATE evaluations
        SET follow_up_answer = ?,
            follow_up_history = ?,
            result = ?
        WHERE id = ? AND student_id = ?
    """, (
        latest_answer,
        json.dumps(follow_up_history),
        json.dumps(result),
        evaluation_id,
        student_id
    ))

    connection.commit()

    updated = cursor.rowcount > 0

    connection.close()

    return updated


# ==================================================
# GET LOGGED-IN STUDENT'S EVALUATION HISTORY
# ==================================================

def get_all_evaluations(student_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            topic,
            explanation,
            initial_result,
            result,
            created_at,
            follow_up_history
        FROM evaluations
        WHERE student_id = ?
        ORDER BY id DESC
    """, (student_id,))

    records = cursor.fetchall()
    connection.close()

    evaluations = []

    for row in records:

        evaluations.append({
            "id": row["id"],
            "topic": row["topic"],
            "explanation": row["explanation"],
            "initial_result": (
                json.loads(row["initial_result"])
                if row["initial_result"] else None
            ),
            "result": json.loads(row["result"]),
            "created_at": row["created_at"],
            "follow_up_history": (
                json.loads(row["follow_up_history"])
                if row["follow_up_history"] else []
            )
        })

    return evaluations


# ==================================================
# STUDENT DASHBOARD STATISTICS
# ==================================================

def get_student_statistics(student_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*) AS total,
               AVG(CAST(json_extract(result, '$.total_score') AS REAL))
               AS average_score
        FROM evaluations
        WHERE student_id = ?
    """, (student_id,))

    row = cursor.fetchone()
    connection.close()

    return {
        "total_evaluations": row["total"] or 0,
        "average_score": round(row["average_score"] or 0, 2)
    }
