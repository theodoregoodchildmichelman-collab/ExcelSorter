from docx import Document
import os

FILE_PATH = "Curriculum Documents/Extracted/планирање на теми 6 одд.docx"

def inspect_docx():
    if not os.path.exists(FILE_PATH):
        print(f"File not found: {FILE_PATH}")
        return

    doc = Document(FILE_PATH)
    
    print(f"Inspecting: {FILE_PATH}")
    for i, table in enumerate(doc.tables):
        print(f"--- Table {i+1} (Rows: {len(table.rows)}) ---")
        if len(table.rows) > 0:
            # Print first 3 rows
            for row in table.rows[:3]:
                cells = [cell.text.strip() for cell in row.cells]
                print(cells)
        print("\n")

if __name__ == "__main__":
    inspect_docx()
