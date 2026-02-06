import streamlit as st
import pandas as pd
from datetime import date
import os
from src.ui import header, footer, apply_styles

header("🛠 Intervention Planner")
apply_styles()

students = pd.read_csv("data/students.csv")

# FORM
with st.form("intervention_form"):
    student = st.selectbox("Student", students["name"])  # FIXED
    itype = st.selectbox("Intervention Type", ["Academic", "Behavioral", "Mentorship"])
    goal = st.text_area("Goal")
    start = st.date_input("Start Date", date.today())
    end = st.date_input("End Date")

    submitted = st.form_submit_button("Save Intervention")

    if submitted:
        new_data = pd.DataFrame([[student, itype, goal, start, end]],
                                columns=["Student", "Type", "Goal", "Start", "End"])

        file_path = "data/interventions.csv"

        # Create file with header if it doesn't exist or is empty
        if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
            new_data.to_csv(file_path, index=False)
        else:
            new_data.to_csv(file_path, mode='a', header=False, index=False)

        st.success("Intervention Saved ✅")

# DISPLAY EXISTING
st.subheader("Existing Interventions")

file_path = "data/interventions.csv"
if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
    try:
        df = pd.read_csv(file_path)
        if df.empty:
            st.info("No interventions recorded yet.")
        else:
            st.dataframe(df)
    except pd.errors.EmptyDataError:
        st.info("No interventions recorded yet.")
else:
    st.info("No interventions recorded yet.")
