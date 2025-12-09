import sqlite3
import csv
import os

DB_NAME = "school_data.db"
CSV_FILE = "students.csv"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    print("Creating tables...")
    
    # 1. Create Students Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            grade_level TEXT NOT NULL,
            learning_profile TEXT DEFAULT ''
        )
    ''')

    # 2. Create Benchmarks Table (Government Standards)
    c.execute('''
        CREATE TABLE IF NOT EXISTS benchmarks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            grade_level TEXT,
            theme TEXT,
            grammar_structure TEXT,
            assessment_standard TEXT
        )
    ''')

    # 3. Create Performance Logs (Grades/Notes)
    c.execute('''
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
    print("Tables created successfully.")

def import_students():
    """Imports students from students.csv if the table is empty."""
    if not os.path.exists(CSV_FILE):
        print(f"Warning: {CSV_FILE} not found. Skipping student import.")
        return

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # Check if students already exist to avoid duplicates
    c.execute("SELECT count(*) FROM students")
    count = c.fetchone()[0]
    
    if count == 0:
        print(f"Importing students from {CSV_FILE}...")
        with open(CSV_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            to_db = [(i['id'], i['name'], i['grade_level']) for i in reader]
        
        c.executemany("INSERT INTO students (id, name, grade_level) VALUES (?, ?, ?);", to_db)
        conn.commit()
        print("Students imported successfully.")
    else:
        print("Students table already has data. Skipping import.")
        
    conn.close()

if __name__ == "__main__":
    init_db()
    import_students()
