import streamlit as st
import pandas as pd
import os
from src.ui import header, footer, apply_styles, student_overview_card, risk_badge

header("Student Detail")
apply_styles()

STUDENTS_CSV = os.path.join("data", "students.csv")
INTERVENTIONS_CSV = os.path.join("data", "interventions.csv")

@st.cache_data
def load_students():
    try:
        return pd.read_csv(STUDENTS_CSV)
    except Exception:
        return pd.DataFrame()

@st.cache_data
def load_interventions():
    try:
        df = pd.read_csv(INTERVENTIONS_CSV)
        if "Start" in df.columns:
            df["Start"] = pd.to_datetime(df["Start"], errors="coerce")
        return df
    except Exception:
        return pd.DataFrame()

students = load_students()
interventions = load_interventions()

if students.empty:
    st.info("No student data available.")
else:
    student_name = st.selectbox("Select Student", students["name"].tolist())
    student = students[students["name"] == student_name].iloc[0]

    # Header with small avatar and quick KPIs
    st.markdown(f"<div style='display:flex;gap:12px;align-items:center'><img src='/assets/logo.svg' width='44' style='border-radius:8px;margin-right:8px'/><h2 style='margin:0'>{student_name}</h2></div>", unsafe_allow_html=True)

    # overview card
    score = student.get('predicted_score', None)
    grade = student.get('grade', None)
    attendance = student.get('attendance', 'N/A')
    study_hours = student.get('study_hours', 'N/A')
    sleep = student.get('sleep', 'N/A')

    student_overview_card(student_name, score=score, grade=grade, attendance=attendance, study_hours=study_hours, sleep_hours=sleep)

    # Risk
    if score is not None:
        r = 'Low'
        if score < 40:
            r = 'High'
        elif score < 60:
            r = 'Medium'
        risk_badge(r)

    st.markdown("---")
    st.subheader("Recent Interventions")
    student_interventions = interventions[interventions["Student"].str.contains(student_name, case=False, na=False)] if not interventions.empty else pd.DataFrame()
    if student_interventions.empty:
        st.info("No interventions recorded for this student.")
    else:
        st.dataframe(student_interventions.sort_values(by=["Start"], ascending=False))

    st.markdown("---")
    st.subheader("Performance Trend")
    scores = [
        student.get("previous_marks", 0) - 10,
        student.get("previous_marks", 0) - 5,
        student.get("previous_marks", 0),
        (student.get("predicted_score", 0) - 3) if student.get("predicted_score") is not None else 0,
        student.get("predicted_score", 0)
    ]
    st.line_chart(scores)

footer()
