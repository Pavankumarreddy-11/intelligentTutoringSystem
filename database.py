import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "database" / "students.db"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            topic TEXT NOT NULL,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            percentage REAL NOT NULL,
            attempted_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(student_id) REFERENCES students(id)
        )""")

def get_or_create_student(name):
    with connect() as con:
        row = con.execute("SELECT id FROM students WHERE name = ? ORDER BY id LIMIT 1", (name,)).fetchone()
        if row:
            return row["id"]
        cur = con.execute("INSERT INTO students(name) VALUES(?)", (name,))
        return cur.lastrowid

def save_attempt(student_id, topic, score, total, percentage):
    with connect() as con:
        con.execute("INSERT INTO attempts(student_id,topic,score,total,percentage) VALUES(?,?,?,?,?)",
                    (student_id, topic, score, total, percentage))

def get_progress(student_id):
    with connect() as con:
        rows = con.execute("""SELECT topic, COUNT(*) AS attempts,
            ROUND(AVG(percentage),1) AS average_score
            FROM attempts WHERE student_id=? GROUP BY topic ORDER BY topic""", (student_id,)).fetchall()
        return [dict(r) for r in rows]

def get_attempts(student_id, limit=20):
    with connect() as con:
        rows = con.execute("""SELECT topic, score, total, percentage, attempted_at
            FROM attempts WHERE student_id=? ORDER BY id DESC LIMIT ?""", (student_id, limit)).fetchall()
        return [dict(r) for r in rows]
