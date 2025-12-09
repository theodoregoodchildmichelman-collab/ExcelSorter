from docx import Document

def create_mock_syllabus():
    doc = Document()
    doc.add_heading('Syllabus 7th Grade', 0)

    table = doc.add_table(rows=1, cols=3)
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'ТЕМА (Theme)'
    hdr_cells[1].text = 'ГРАМАТИЧКИ СТРУКТУРИ (Grammar)'
    hdr_cells[2].text = 'СТАНДАРДИ ЗА ОЦЕНУВАЊЕ (Standards)'

    data = [
        ("Food and Drink", "Countable/Uncountable nouns", "Can order a meal"),
        ("Travel", "Present Perfect", "Can ask for directions"),
        ("Hobbies", "Gerunds", "Can describe free time activities")
    ]

    for theme, grammar, standard in data:
        row_cells = table.add_row().cells
        row_cells[0].text = theme
        row_cells[1].text = grammar
        row_cells[2].text = standard

    doc.save('mock_syllabus_7th_grade.docx')
    print("Created mock_syllabus_7th_grade.docx")

if __name__ == "__main__":
    create_mock_syllabus()
