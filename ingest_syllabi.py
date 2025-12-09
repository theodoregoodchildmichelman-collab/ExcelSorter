import os
import sqlite3
from docx import Document

DB_NAME = "school_data.db"

def connect_db():
    return sqlite3.connect(DB_NAME)

def ingest_docx(file_path):
    """Parses a single .docx file and inserts benchmarks into the database."""
    print(f"Processing: {file_path}")
    doc = Document(file_path)
    conn = connect_db()
    cursor = conn.cursor()
    
    # Attempt to guess grade level from filename (simplistic approach)
    grade_level = "Unknown"
    if "7" in file_path:
        grade_level = "7th Grade"
    elif "8" in file_path:
        grade_level = "8th Grade"
    elif "9" in file_path:
        grade_level = "9th Grade"
    elif "6" in file_path:
        grade_level = "6th Grade"

    count = 0
    for table in doc.tables:
        # Identify columns by header
        headers = {}
        first_row = table.rows[0]
        for idx, cell in enumerate(first_row.cells):
            text = cell.text.strip().upper()
            if "ТЕМА" in text:
                headers['theme'] = idx
            elif "ГРАМАТИЧКИ" in text or "GRAMMAR" in text:
                headers['grammar'] = idx
            elif "СТАНДАРДИ" in text or "STANDARDS" in text:
                headers['standard'] = idx
        
        if not headers:
            continue # Skip tables that don't look like syllabus tables

        # Iterate through data rows
        for row in table.rows[1:]:
            try:
                theme = row.cells[headers.get('theme')].text.strip() if 'theme' in headers else ""
                grammar = row.cells[headers.get('grammar')].text.strip() if 'grammar' in headers else ""
                standard = row.cells[headers.get('standard')].text.strip() if 'standard' in headers else ""

                if standard: # Only insert if there's a standard
                    cursor.execute('''
                        INSERT INTO benchmarks (grade_level, theme, grammar_structure, assessment_standard)
                        VALUES (?, ?, ?, ?)
                    ''', (grade_level, theme, grammar, standard))
                    count += 1
            except IndexError:
                continue # Handle cases where rows might have fewer cells

    conn.commit()
    conn.close()
    print(f"Inserted {count} benchmarks from {file_path}")

def main():
    # Scan for .docx files in the current directory
    files = [f for f in os.listdir('.') if f.endswith('.docx') and not f.startswith('~$')]
    
    if not files:
        print("No .docx files found in the current directory.")
        return

    for f in files:
        ingest_docx(f)

if __name__ == "__main__":
    main()
