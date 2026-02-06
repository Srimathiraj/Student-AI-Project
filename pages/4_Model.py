import streamlit as st
import time
import pandas as pd
import os
from src.ui import header, footer, apply_styles

header("Model Training & Prediction")
apply_styles()

st.write("Train a simple model (simulated) and run predictions on the student dataset.")

STUDENTS_CSV = os.path.join("data", "students.csv")

@st.cache_data
def load_students():
    try:
        return pd.read_csv(STUDENTS_CSV)
    except Exception:
        return pd.DataFrame()

students = load_students()

if students.empty:
    st.info("No student data available to train on.")
else:
    if st.button("Train Model"):
        with st.spinner("Training model..."):
            time.sleep(2)
            st.success("Model trained — simulated results")
            st.download_button("Download model (simulated)", data=b"model-binary", file_name="model.bin")

    st.markdown("---")
    st.subheader("Batch Predict")
    if st.button("Run predictions on all students"):
        with st.spinner("Running predictions..."):
            time.sleep(1)
            students['predicted_score'] = students.get('predicted_score', 60)
            st.success("Predictions updated (simulated)")
            st.dataframe(students[['name', 'predicted_score', 'grade']].head(20))

footer()