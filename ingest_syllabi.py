import os
import sqlite3
from docx import Document

# Configuration
DB_NAME = "school_data.db"
DOCS_DIR = "Curriculum Documents/Extracted"

def connect_db():
    return sqlite3.connect(DB_NAME)

def parse_docx(file_path, filename):
    """Parses a single docx file for curriculum data."""
    print(f"Processing: {filename}")
    try:
        doc = Document(file_path)
    except Exception as e:
        print(f"Error opening {filename}: {e}")
        return []
    
    # Guess grade level
    grade_level = "Unknown"
    # Normalize filename to find digits
    clean_name = filename.replace(".", " ").replace("-", " ")
    for part in clean_name.split():
        if part.isdigit():
            grade_level = f"{part}th Grade"
            break
            
    benchmarks_found = []
    current_theme = "General"

    for table in doc.tables:
        # Flatten all text in the table to check for keywords
        full_text = " ".join([cell.text.strip() for row in table.rows for cell in row.cells])
        
        # Check for Theme Definition
        if "Тема" in full_text or "Teмa" in full_text: # Cyrillic and Latin T
            # Try to extract the specific theme name
            # Usually in the format "Theme X: Name"
            for row in table.rows:
                for cell in row.cells:
                    if "Тема" in cell.text or "Teмa" in cell.text:
                        # Extract just the first line or the part after the colon
                        lines = cell.text.split('\n')
                        for line in lines:
                            if "Тема" in line or "Teмa" in line:
                                current_theme = line.strip()
                                break
        
        # Check for Language Functions (Grammar/Standards)
        # Look for "Јазични функции"
        for row in table.rows:
            for cell in row.cells:
                if "Јазични функции" in cell.text:
                    # This cell contains the standards
                    # Split by newlines
                    lines = cell.text.split('\n')
                    for line in lines:
                        line = line.strip()
                        if "Јазични функции" in line:
                            continue # Skip the header
                        if not line:
                            continue
                        
                        # We treat these lines as both Grammar and Standard for now
                        # or we can leave grammar empty
                        grammar = "See Standard"
                        standard = line
                        
                        benchmarks_found.append((grade_level, current_theme, grammar, standard))

    return benchmarks_found

def save_to_db(benchmarks):
    conn = connect_db()
    c = conn.cursor()
    
    count = 0
    for b in benchmarks:
        # Check if duplicate (optional, but good practice)
        # For now, just insert
        c.execute('''
            INSERT INTO benchmarks (grade_level, theme, grammar_structure, assessment_standard)
            VALUES (?, ?, ?, ?)
        ''', b)
        count += 1
        
    conn.commit()
    conn.close()
    print(f"Saved {count} benchmarks to database.")

def main():
    all_benchmarks = []
    
    if not os.path.exists(DOCS_DIR):
        print(f"Directory not found: {DOCS_DIR}")
        return

    # Loop through all files in directory
    for filename in os.listdir(DOCS_DIR):
        if filename.endswith(".docx") and not filename.startswith("~"):
            file_path = os.path.join(DOCS_DIR, filename)
            data = parse_docx(file_path, filename)
            all_benchmarks.extend(data)

    if all_benchmarks:
        save_to_db(all_benchmarks)
    else:
        print("No benchmarks found. The parser might need further adjustment.")

if __name__ == "__main__":
    main()
