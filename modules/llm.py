import google.generativeai as genai
import json
import os
import streamlit as st

def configure_genai(api_key=None):
    """Configures the Gemini API."""
    if not api_key:
        api_key = os.getenv("GEMINI_API_KEY")
    
    if api_key:
        genai.configure(api_key=api_key)
        return True
    return False

def get_model():
    """Returns the GenerativeModel instance."""
    return genai.GenerativeModel('gemini-pro')

def parse_dictation(text, students_list, benchmarks_summary):
    """Parses teacher dictation into structured data."""
    model = get_model()
    
    prompt = f"""
    You are a data extraction assistant for a teacher.
    Extract the following information from the text:
    - student_name: Must be one of {students_list}. If not found, return null.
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
        json_str = response.text.replace('```json', '').replace('```', '').strip()
        return json.loads(json_str)
    except Exception as e:
        print(f"LLM Error: {e}")
        return None

def generate_remedial_content(student_name, grade_level, weaknesses):
    """Generates a remedial worksheet."""
    model = get_model()
    
    issues_text = "\n".join([f"- Grammar: {w['grammar']}, Standard: {w['standard']}" for w in weaknesses])
    
    prompt = f"""
    Create a remedial worksheet for {student_name}, a {grade_level} student.
    They failed to meet the following standards:
    {issues_text}
    
    Create a 1-page worksheet with 5 exercises that target these specific weaknesses.
    Output in Markdown format.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating content: {e}"

def generate_report_card(student_name, grade_level, performance_summary):
    """Generates a narrative report card."""
    model = get_model()
    
    prompt = f"""
    Write a short, encouraging report card comment for {student_name} ({grade_level}).
    
    Performance Summary:
    {performance_summary}
    
    Highlight strengths and areas for improvement. Keep it professional but warm.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating report: {e}"
