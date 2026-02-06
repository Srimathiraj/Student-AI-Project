import streamlit as st
import pandas as pd
import os
from src.ui import header, footer, apply_styles

header("📋 Students", "Browse and manage student records")
apply_styles()

STUDENTS_CSV = os.path.join("data", "students.csv")

@st.cache_data
def load_students():
    try:
        return pd.read_csv(STUDENTS_CSV)
    except Exception:
        return pd.DataFrame(columns=["name", "study_hours", "attendance", "sleep", "previous_marks", "internet_usage", "predicted_score", "grade"])

students = load_students()

st.subheader("Student Directory")
search = st.text_input("Search by name")

if search:
    filtered = students[students["name"].str.contains(search, case=False, na=False)]
else:
    filtered = students

col1, col2 = st.columns(2)
with col1:
    st.metric("Total Students", len(students))
with col2:
    at_risk = int(((students.get("predicted_score") < 50) | (students.get("grade") == "F")).sum()) if not students.empty else 0
    st.metric("At-risk", at_risk)

if filtered.empty:
    st.info("No students found.")
else:
    # render a small HTML table with badges
    def risk_level(score, grade):
        if pd.notna(score):
            if score < 40:
                return "<span class='badge badge-poor'>High</span>"
            elif score < 60:
                return "<span class='badge badge-fair'>Medium</span>"
            else:
                return "<span class='badge badge-good'>Low</span>"
        if pd.notna(grade):
            return "<span class='badge badge-poor'>High</span>" if grade == 'F' else "<span class='badge badge-good'>Low</span>"
        return "<span class='badge badge-fair'>Unknown</span>"

    rows = []
    for _, r in filtered.iterrows():
        name = r.get('name','N/A')
        score = r.get('predicted_score')
        grade = r.get('grade')
        rl = risk_level(score, grade)
        rows.append(f"<tr><td class='name-cell'>{name}</td><td>{int(score) if pd.notna(score) else '—'}</td><td>{rl}</td></tr>")

    table_html = """
    <table class='students-table' style='width:100%;border-spacing:0 8px'>
        <thead><tr style='text-align:left;color:var(--muted)'><th>Name</th><th>Score</th><th>Risk Level</th></tr></thead>
        <tbody>""" + "".join(rows) + """</tbody></table>"""

    st.markdown(table_html, unsafe_allow_html=True)
    st.download_button("Export students", filtered.to_csv(index=False).encode('utf-8'), file_name='students.csv')

st.markdown("---")
if st.button("Refresh"):
    st.experimental_rerun()

footer()

