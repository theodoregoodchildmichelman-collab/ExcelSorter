import sqlite3
import os

DB_NAME = "school_data.db"

def create_database():
    """Creates the SQLite database and tables."""
    if os.path.exists(DB_NAME):
        print(f"Database '{DB_NAME}' already exists.")
        # Optional: Ask user if they want to overwrite or just connect.
        # For now, we'll just connect and ensure tables exist.
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 1. Students Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            grade_level TEXT,
            learning_profile TEXT
        )
    ''')

    # 2. Benchmarks Table (Government Standards)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS benchmarks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            grade_level TEXT,
            theme TEXT,
            grammar_structure TEXT,
            assessment_standard TEXT
        )
    ''')

    # 3. Performance Logs Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS performance_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            benchmark_id INTEGER,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            score INTEGER,
            max_score INTEGER,
            raw_notes TEXT,
            FOREIGN KEY (student_id) REFERENCES students (id),
            FOREIGN KEY (benchmark_id) REFERENCES benchmarks (id)
        )
    ''')

    conn.commit()
    conn.close()
    print(f"Database '{DB_NAME}' initialized successfully.")

if __name__ == "__main__":
    create_database()
