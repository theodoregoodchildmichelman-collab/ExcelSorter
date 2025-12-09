import sqlite3
import pandas as pd
import os

DB_NAME = "school_data.db"

def get_connection():
    """Establishes a connection to the SQLite database."""
    return sqlite3.connect(DB_NAME)

def init_db():
    """Ensures the database and tables exist."""
    if not os.path.exists(DB_NAME):
        # In a real scenario, we might want to run setup_db.py logic here
        pass
    return True

# --- Students ---
def get_students():
    """Fetches all students as a DataFrame."""
    conn = get_connection()
    try:
        df = pd.read_sql("SELECT * FROM students", conn)
    finally:
        conn.close()
    return df

def add_student(name, grade_level):
    """Adds a new student to the database."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO students (name, grade_level) VALUES (?, ?)", (name, grade_level))
        conn.commit()
    finally:
        conn.close()

def get_student_by_id(student_id):
    """Fetches a single student's details."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
        row = cursor.fetchone()
        if row:
            return {"id": row[0], "name": row[1], "grade_level": row[2], "learning_profile": row[3]}
        return None
    finally:
        conn.close()

# --- Benchmarks ---
def get_benchmarks():
    """Fetches all benchmarks as a DataFrame."""
    conn = get_connection()
    try:
        df = pd.read_sql("SELECT * FROM benchmarks", conn)
    finally:
        conn.close()
    return df

# --- Performance Logs ---
def log_performance(student_id, benchmark_id, score, max_score, raw_notes):
    """Inserts a new performance log."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO performance_logs (student_id, benchmark_id, score, max_score, raw_notes)
            VALUES (?, ?, ?, ?, ?)
        ''', (student_id, benchmark_id, score, max_score, raw_notes))
        conn.commit()
    finally:
        conn.close()

def get_performance_logs(student_id=None):
    """Fetches performance logs, optionally filtered by student_id."""
    conn = get_connection()
    query = '''
        SELECT 
            p.id,
            s.id as student_id,
            s.name,
            b.id as benchmark_id,
            b.theme,
            b.grammar_structure,
            b.assessment_standard,
            p.score,
            p.max_score,
            p.date,
            p.raw_notes
        FROM performance_logs p
        JOIN students s ON p.student_id = s.id
        JOIN benchmarks b ON p.benchmark_id = b.id
    '''
    params = []
    if student_id:
        query += " WHERE p.student_id = ?"
        params.append(student_id)
    
    query += " ORDER BY p.date DESC"
    
    try:
        df = pd.read_sql(query, conn, params=params)
        if not df.empty:
            df['percentage'] = (df['score'] / df['max_score']) * 100
    finally:
        conn.close()
    return df
