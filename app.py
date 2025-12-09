import streamlit as st
import sqlite3
import pandas as pd
import google.generativeai as genai
import os
import json
from datetime import datetime

# --- Configuration ---
st.set_page_config(page_title="Smart Teacher's Assistant", layout="wide")
DB_NAME = "school_data.db"

# --- Database Functions ---
def get_connection():
    return sqlite3.connect(DB_NAME)

def get_students():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM students", conn)
    conn.close()
    return df

def get_benchmarks():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM benchmarks", conn)
    conn.close()
    return df

def add_student(name, grade_level):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO students (name, grade_level) VALUES (?, ?)", (name, grade_level))
    conn.commit()
    conn.close()

def log_performance(student_id, benchmark_id, score, max_score, raw_notes):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO performance_logs (student_id, benchmark_id, score, max_score, raw_notes)
        VALUES (?, ?, ?, ?, ?)
    ''', (student_id, benchmark_id, score, max_score, raw_notes))
    conn.commit()
    conn.close()

# --- LLM Functions ---
def configure_genai():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        api_key = st.sidebar.text_input("Enter Google Gemini API Key", type="password")
    
    if api_key:
        genai.configure(api_key=api_key)
        return True
    return False

def parse_dictation(text, students_df, benchmarks_df):
    model = genai.GenerativeModel('gemini-pro')
    
    student_names = students_df['name'].tolist()
    benchmarks_summary = benchmarks_df.to_dict(orient='records')
    
    prompt = f"""
    You are a data extraction assistant for a teacher.
    Extract the following information from the text:
    - student_name: Must be one of {student_names}. If not found, return null.
    - score: The score obtained.
    - max_score: The maximum possible score.
    - relevant_benchmark_id: The ID of the benchmark that best matches the context.
    
    Benchmarks:
    {json.dumps(benchmarks_summary)}
    
    Text: "{text}"
    
    Return ONLY a JSON object with keys: student_name, score, max_score, relevant_benchmark_id.
    """
    
    try:
        response = model.generate_content(prompt)
        # Clean up json string if needed (sometimes LLMs add markdown)
        json_str = response.text.replace('```json', '').replace('```', '').strip()
        return json.loads(json_str)
    except Exception as e:
        st.error(f"LLM Error: {e}")
        return None

# --- UI Layout ---
st.title("🎓 Smart Teacher's Assistant")

# Sidebar for Setup
with st.sidebar:
    st.header("Setup")
    if not configure_genai():
        st.warning("Please provide an API Key to use AI features.")
    
    st.subheader("Add Student")
    new_student_name = st.text_input("Name")
    new_student_grade = st.selectbox("Grade", ["6th Grade", "7th Grade", "8th Grade", "9th Grade"])
    if st.button("Add Student"):
        if new_student_name:
            add_student(new_student_name, new_student_grade)
            st.success(f"Added {new_student_name}")
            st.rerun()

# Main Area
tab1, tab2 = st.tabs(["📝 Teacher Dictation", "📊 Dashboard"])

with tab1:
    st.subheader("Magic Input")
    dictation_text = st.text_area("Enter your observation (e.g., 'Igor got a 2/10 on the test about ordering food')")
    
    if st.button("Process Dictation"):
        if not dictation_text:
            st.warning("Please enter some text.")
        else:
            students = get_students()
            benchmarks = get_benchmarks()
            
            if students.empty:
                st.error("No students found. Please add students in the sidebar.")
            elif benchmarks.empty:
                st.error("No benchmarks found. Please ingest syllabus first.")
            else:
                with st.spinner("Analyzing..."):
                    result = parse_dictation(dictation_text, students, benchmarks)
                
                if result:
                    st.write("### Extracted Data")
                    st.json(result)
                    
                    # Verify student exists
                    student_row = students[students['name'] == result.get('student_name')]
                    if not student_row.empty:
                        student_id = int(student_row.iloc[0]['id'])
                        benchmark_id = result.get('relevant_benchmark_id')
                        
                        if st.button("Confirm & Save"):
                            log_performance(
                                student_id, 
                                benchmark_id, 
                                result.get('score'), 
                                result.get('max_score'), 
                                dictation_text
                            )
                            st.success("Saved to database!")
                    else:
                        st.error(f"Student '{result.get('student_name')}' not found in database.")

with tab2:
    st.subheader("Student Performance")
    
    conn = get_connection()
    query = '''
        SELECT 
            s.id as student_id,
            s.name,
            b.theme,
            b.grammar_structure,
            b.assessment_standard,
            p.score,
            p.max_score,
            p.date
        FROM performance_logs p
        JOIN students s ON p.student_id = s.id
        JOIN benchmarks b ON p.benchmark_id = b.id
    '''
    logs_df = pd.read_sql(query, conn)
    conn.close()
    
    if logs_df.empty:
        st.info("No performance data yet.")
    else:
        # Calculate percentages
        logs_df['percentage'] = (logs_df['score'] / logs_df['max_score']) * 100
        
        # Display Master View
        st.dataframe(logs_df)
        
        st.markdown("---")
        st.subheader("Remedial Content Generator")
        
        # Select Student
        student_names = logs_df['name'].unique()
        selected_student = st.selectbox("Select Student for Remedial Pack", student_names)
        
        if selected_student:
            student_data = logs_df[logs_df['name'] == selected_student]
            
            # Find weak areas (e.g., score < 60%)
            weak_areas = student_data[student_data['percentage'] < 60]
            
            if weak_areas.empty:
                st.success(f"{selected_student} is doing great! No remedial content needed based on current logs.")
            else:
                st.write(f"Found {len(weak_areas)} areas for improvement:")
                st.dataframe(weak_areas[['theme', 'grammar_structure', 'assessment_standard', 'score', 'max_score']])
                
                if st.button("Generate Remedial Pack"):
                    # Prepare prompt context
                    issues = []
                    for _, row in weak_areas.iterrows():
                        issues.append(f"- Grammar: {row['grammar_structure']}, Standard: {row['assessment_standard']}")
                    
                    issues_text = "\n".join(issues)
                    grade_level = "7th Grade" # Ideally fetch from student profile
                    
                    prompt = f"""
                    Create a remedial worksheet for a {grade_level} student.
                    They failed to meet the following standards:
                    {issues_text}
                    
                    Create a 1-page worksheet with 5 exercises that target these specific weaknesses.
                    Output in Markdown format.
                    """
                    
                    with st.spinner("Generating worksheet..."):
                        model = genai.GenerativeModel('gemini-pro')
                        try:
                            response = model.generate_content(prompt)
                            st.markdown("### Remedial Worksheet")
                            st.markdown(response.text)
                            st.download_button("Download Worksheet", response.text, file_name=f"{selected_student}_remedial.md")
                        except Exception as e:
                            st.error(f"Generation Error: {e}")
