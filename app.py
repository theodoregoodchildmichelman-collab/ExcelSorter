import streamlit as st
import pandas as pd
from modules import database as db
from modules import llm
from modules import styles
from modules import analytics

# --- Configuration ---
st.set_page_config(page_title="Smart Teacher's Assistant", layout="wide", page_icon="🎓")
styles.apply_custom_css(st)

# --- Sidebar & Navigation ---
with st.sidebar:
    st.title("🎓 Smart Teacher")
    
    # API Key Setup
    if not llm.configure_genai():
        api_key = st.text_input("Enter Gemini API Key", type="password")
        if api_key:
            llm.configure_genai(api_key)
            st.success("API Key set!")
        else:
            st.warning("API Key required for AI features.")
    
    st.markdown("---")
    page = st.radio("Navigation", ["Dashboard", "Magic Input", "Syllabus Viewer", "Student Profiles"])
    
    st.markdown("---")
    st.subheader("Quick Add Student")
    new_name = st.text_input("Name")
    new_grade = st.selectbox("Grade", ["6th Grade", "7th Grade", "8th Grade", "9th Grade"])
    if st.button("Add Student"):
        if new_name:
            db.add_student(new_name, new_grade)
            st.success(f"Added {new_name}")
            st.rerun()

# --- Page: Dashboard ---
if page == "Dashboard":
    st.title("📊 Class Overview")
    
    logs = db.get_performance_logs()
    metrics = analytics.calculate_class_metrics(logs)
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Students", metrics['total_students'])
    col2.metric("Class Average", f"{metrics['avg_score']}%")
    col3.metric("Students At Risk", metrics['at_risk_count'], delta_color="inverse")
    
    st.markdown("---")
    
    col_chart, col_recent = st.columns([2, 1])
    
    with col_chart:
        st.subheader("Performance by Theme")
        chart = analytics.get_theme_performance_chart(logs)
        if chart:
            st.altair_chart(chart, use_container_width=True)
        else:
            st.info("No data to display.")
            
    with col_recent:
        st.subheader("Recent Activity")
        if not logs.empty:
            recent_logs = logs.head(5)[['name', 'theme', 'score', 'max_score']]
            st.dataframe(recent_logs, hide_index=True)
        else:
            st.info("No recent activity.")

# --- Page: Magic Input ---
elif page == "Magic Input":
    st.title("📝 Teacher Dictation")
    st.markdown("Dictate or type your observations. The AI will extract the data automatically.")
    
    dictation_text = st.text_area("Observation", height=150, placeholder="Example: Igor got a 8/10 on the test about ordering food.")
    
    if st.button("Process Observation"):
        if not dictation_text:
            st.warning("Please enter some text.")
        else:
            students = db.get_students()
            benchmarks = db.get_benchmarks()
            
            if students.empty:
                st.error("No students found.")
            elif benchmarks.empty:
                st.error("No benchmarks found.")
            else:
                with st.spinner("Analyzing with Gemini AI..."):
                    result = llm.parse_dictation(dictation_text, students['name'].tolist(), benchmarks.to_dict(orient='records'))
                
                if result:
                    st.success("Data Extracted Successfully!")
                    
                    with st.expander("Review Extracted Data", expanded=True):
                        col1, col2 = st.columns(2)
                        col1.json(result)
                        
                        # Find IDs
                        student_row = students[students['name'] == result.get('student_name')]
                        
                        if not student_row.empty:
                            student_id = int(student_row.iloc[0]['id'])
                            benchmark_id = result.get('relevant_benchmark_id')
                            
                            if col2.button("Confirm & Save to Database"):
                                db.log_performance(
                                    student_id, 
                                    benchmark_id, 
                                    result.get('score'), 
                                    result.get('max_score'), 
                                    dictation_text
                                )
                                st.toast("Saved to database!", icon="✅")
                        else:
                            st.error(f"Student '{result.get('student_name')}' not found.")

# --- Page: Syllabus Viewer ---
elif page == "Syllabus Viewer":
    st.title("📚 Syllabus & Benchmarks")
    
    benchmarks = db.get_benchmarks()
    if benchmarks.empty:
        st.info("No benchmarks found. Please run the ingestor script.")
    else:
        # Filters
        grades = ["All"] + list(benchmarks['grade_level'].unique())
        selected_grade = st.selectbox("Filter by Grade", grades)
        
        if selected_grade != "All":
            benchmarks = benchmarks[benchmarks['grade_level'] == selected_grade]
        
        st.dataframe(benchmarks, use_container_width=True)

# --- Page: Student Profiles ---
elif page == "Student Profiles":
    st.title("🧑‍🎓 Student Profiles")
    
    students = db.get_students()
    if students.empty:
        st.info("No students found.")
    else:
        selected_student_name = st.selectbox("Select Student", students['name'])
        student_data = students[students['name'] == selected_student_name].iloc[0]
        student_id = int(student_data['id'])
        
        # Profile Header
        st.header(f"{student_data['name']}")
        st.caption(f"Grade: {student_data['grade_level']}")
        
        # Tabs for different views
        tab_overview, tab_remedial, tab_report = st.tabs(["Overview", "Remedial Generator", "Report Card"])
        
        logs = db.get_performance_logs(student_id)
        
        with tab_overview:
            if logs.empty:
                st.info("No performance data for this student.")
            else:
                # Progress Chart
                chart = analytics.get_student_progress_chart(logs)
                st.altair_chart(chart, use_container_width=True)
                
                # History Table
                st.subheader("History")
                st.dataframe(logs[['date', 'theme', 'grammar_structure', 'score', 'max_score', 'percentage']], use_container_width=True)
        
        with tab_remedial:
            st.subheader("Generate Remedial Content")
            if logs.empty:
                st.info("Need performance data to generate content.")
            else:
                weaknesses = logs[logs['percentage'] < 60]
                if weaknesses.empty:
                    st.success("No weak areas detected based on current thresholds.")
                else:
                    st.write(f"Found {len(weaknesses)} weak areas.")
                    if st.button("Generate Worksheet"):
                        with st.spinner("Generating worksheet..."):
                            weak_list = []
                            for _, row in weaknesses.iterrows():
                                weak_list.append({'grammar': row['grammar_structure'], 'standard': row['assessment_standard']})
                            
                            content = llm.generate_remedial_content(student_data['name'], student_data['grade_level'], weak_list)
                            st.markdown(content)
                            st.download_button("Download Worksheet", content, file_name=f"{student_data['name']}_worksheet.md")

        with tab_report:
            st.subheader("Generate Report Card Comment")
            if st.button("Generate Comment"):
                if logs.empty:
                    st.warning("No data available to generate a report.")
                else:
                    with st.spinner("Writing report..."):
                        # Summarize performance for the prompt
                        avg = logs['percentage'].mean()
                        themes = logs['theme'].unique()
                        summary = f"Average Score: {avg:.1f}%. Covered themes: {', '.join(themes)}."
                        
                        comment = llm.generate_report_card(student_data['name'], student_data['grade_level'], summary)
                        st.text_area("Report Card Comment", comment, height=200)
