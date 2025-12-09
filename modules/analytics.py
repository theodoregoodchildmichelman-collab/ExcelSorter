import pandas as pd
import altair as alt

def calculate_class_metrics(logs_df):
    """Calculates high-level class metrics."""
    if logs_df.empty:
        return {
            "total_students": 0,
            "avg_score": 0,
            "at_risk_count": 0
        }
    
    total_students = logs_df['student_id'].nunique()
    avg_score = logs_df['percentage'].mean()
    
    # Identify "At Risk" students (avg score < 60%)
    student_avgs = logs_df.groupby('student_id')['percentage'].mean()
    at_risk_count = (student_avgs < 60).sum()
    
    return {
        "total_students": total_students,
        "avg_score": round(avg_score, 1),
        "at_risk_count": at_risk_count
    }

def get_theme_performance_chart(logs_df):
    """Creates a bar chart of average scores by theme."""
    if logs_df.empty:
        return None
    
    theme_avg = logs_df.groupby('theme')['percentage'].mean().reset_index()
    
    chart = alt.Chart(theme_avg).mark_bar().encode(
        x=alt.X('theme', sort='-y', title='Theme'),
        y=alt.Y('percentage', title='Average Score (%)'),
        color=alt.Color('percentage', scale=alt.Scale(scheme='redyellowgreen'), legend=None),
        tooltip=['theme', 'percentage']
    ).properties(
        title="Performance by Theme",
        height=300
    )
    return chart

def get_student_progress_chart(student_logs_df):
    """Creates a line chart of a student's scores over time."""
    if student_logs_df.empty:
        return None
        
    chart = alt.Chart(student_logs_df).mark_line(point=True).encode(
        x=alt.X('date', title='Date'),
        y=alt.Y('percentage', title='Score (%)', scale=alt.Scale(domain=[0, 100])),
        tooltip=['date', 'theme', 'percentage']
    ).properties(
        title="Progress Over Time",
        height=300
    )
    return chart
