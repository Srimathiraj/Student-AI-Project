import streamlit as st
import pandas as pd
try:
    import plotly.express as px
except Exception:
    px = None
    # streamlit will still render the page; charts will be skipped when px is None

import os
from datetime import date, timedelta
from src.ui import header, footer, apply_styles, kpi_card

st.set_page_config(page_title="Dashboard", layout="wide")

header("📊 Background Dashboard", "Overview of students and interventions")
apply_styles()

DATA_DIR = "data"
STUDENTS_CSV = os.path.join(DATA_DIR, "students.csv")
INTERVENTIONS_CSV = os.path.join(DATA_DIR, "interventions.csv")

# --- Helpers ---
def ensure_interventions_csv():
    """Create interventions CSV with headers if missing or empty."""
    cols = ["Student", "Type", "Goal", "Start", "End"]
    if not os.path.exists(INTERVENTIONS_CSV) or os.path.getsize(INTERVENTIONS_CSV) == 0:
        pd.DataFrame(columns=cols).to_csv(INTERVENTIONS_CSV, index=False)


@st.cache_data
def load_students():
    df = pd.DataFrame()
    try:
        df = pd.read_csv(STUDENTS_CSV)
    except Exception:
        # return empty DataFrame with expected columns
        df = pd.DataFrame(columns=["name", "study_hours", "attendance", "sleep", "previous_marks", "internet_usage", "predicted_score", "grade"])
    return df


@st.cache_data
def load_interventions():
    ensure_interventions_csv()
    try:
        df = pd.read_csv(INTERVENTIONS_CSV)
        # parse dates safely
        if "Start" in df.columns:
            df["Start"] = pd.to_datetime(df["Start"], errors="coerce")
        if "End" in df.columns:
            df["End"] = pd.to_datetime(df["End"], errors="coerce")
    except pd.errors.EmptyDataError:
        df = pd.DataFrame(columns=["Student", "Type", "Goal", "Start", "End"])
    except Exception:
        df = pd.DataFrame(columns=["Student", "Type", "Goal", "Start", "End"])
    return df


students = load_students()
interventions = load_interventions()

# --- Sidebar: filters & options ---
st.sidebar.header("Filters & Settings")
# Background option (image upload OR gradient)
bg_choice = st.sidebar.selectbox("Background", ["Gradient (default)", "Upload Image", "None"])
if bg_choice == "Upload Image":
    img_file = st.sidebar.file_uploader("Upload background image", type=["png", "jpg", "jpeg"])
    if img_file is not None:
        # apply as page background
        img_bytes = img_file.read()
        b64 = st.experimental_get_query_params  # placeholder to avoid linter
        st.markdown(
            f"<style> .stApp {{background-image: url(data:image/png;base64,{img_bytes.hex()}); background-size: cover;}}</style>",
            unsafe_allow_html=True,
        )

# Date range filter
today = date.today()
default_start = today - timedelta(days=90)
min_date = interventions["Start"].min().date() if (not interventions.empty and interventions["Start"].notna().any()) else default_start
max_date = interventions["End"].max().date() if (not interventions.empty and interventions["End"].notna().any()) else today
try:
    date_range = st.sidebar.date_input("Date range", [min_date, max_date])
except Exception:
    date_range = [default_start, today]

# Intervention type filter
available_types = interventions["Type"].dropna().unique().tolist() if not interventions.empty else []
selected_types = st.sidebar.multiselect("Intervention Type", options=available_types, default=available_types)

# Student search
student_search = st.sidebar.text_input("Student name contains")

# --- Main ---
st.title("📊 Background Dashboard")
st.markdown("**Overview of students and interventions**")

# KPIs
# compute values
today_ts = pd.Timestamp(today)
active = 0
if not interventions.empty and "Start" in interventions.columns and "End" in interventions.columns:
    mask_active = interventions["Start"].notna() & interventions["End"].notna() & (interventions["Start"] <= today_ts) & (interventions["End"] >= today_ts)
    active = int(mask_active.sum())

at_risk = 0
if not students.empty:
    if "predicted_score" in students.columns:
        at_risk = int((students["predicted_score"] < 50).sum())
    elif "grade" in students.columns:
        at_risk = int((students["grade"] == "F").sum())

col1, col2, col3 = st.columns(3)
with col1:
    kpi_card("Total students", len(students), bg="linear-gradient(135deg,#06b6d4,#7c3aed)")
with col2:
    kpi_card("Active interventions", active, bg="linear-gradient(135deg,#f59e0b,#f97316)")
with col3:
    kpi_card("At-risk students", at_risk, bg="linear-gradient(135deg,#ef4444,#f43f5e)")

st.markdown("---")

# Filter interventions table
filtered = interventions.copy()
# apply date range
if len(date_range) == 2:
    start_d, end_d = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    if "Start" in filtered.columns:
        filtered = filtered[ (filtered["Start"].isna()) | ((filtered["Start"] >= start_d) & (filtered["Start"] <= end_d)) ]
# apply type filter
if selected_types:
    filtered = filtered[ filtered["Type"].isin(selected_types) ]
# student search
if student_search:
    filtered = filtered[ filtered["Student"].str.contains(student_search, case=False, na=False) ]

# Charts
c1, c2 = st.columns([2, 3])
with c1:
    st.subheader("Interventions by Type")
    if px is None:
        st.info("Plotly is not available; install it to see charts.")
    else:
        if not interventions.empty and "Type" in interventions.columns and not interventions["Type"].dropna().empty:
            type_counts = interventions["Type"].value_counts().reset_index()
            type_counts.columns = ["Type", "Count"]
            fig_bar = px.bar(type_counts, x="Type", y="Count", color="Type", height=350)
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("No intervention types to display.")

with c2:
    st.subheader("Interventions over Time")
    if px is None:
        st.info("Plotly is not available; install it to see charts.")
    else:
        if not interventions.empty and "Start" in interventions.columns and interventions["Start"].notna().any():
            timeline = interventions.copy()
            timeline["StartMonth"] = timeline["Start"].dt.to_period('M').dt.to_timestamp()
            timeline_counts = timeline.groupby("StartMonth").size().reset_index(name="Count")
            fig_line = px.line(timeline_counts, x="StartMonth", y="Count", markers=True, height=350)
            st.plotly_chart(fig_line, use_container_width=True)
        else:
            st.info("No timeline data to display.")

st.markdown("---")

# Interventions table + export
st.subheader("Interventions Table")
if filtered.empty:
    st.info("No interventions found for the selected filters.")
else:
    st.dataframe(filtered.sort_values(by=["Start"], ascending=False))
    csv = filtered.to_csv(index=False).encode('utf-8')
    st.download_button(label="Export filtered interventions", data=csv, file_name='interventions_filtered.csv', mime='text/csv')

# Students distribution
st.markdown("---")
st.subheader("Students distribution")
if not students.empty:
    cols = st.columns(2)
    with cols[0]:
        if px is None:
            st.info("Plotly is not available; install it to see charts.")
        else:
            if "grade" in students.columns:
                grade_counts = students["grade"].value_counts().reset_index()
                grade_counts.columns = ["Grade", "Count"]
                fig_pie = px.pie(grade_counts, names="Grade", values="Count", height=350)
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.info("No grade data available.")
    with cols[1]:
        st.write(students.head(10))
else:
    st.info("No student data available.")

st.markdown("---")
st.caption("Background Dashboard — showing KPIs, charts and tables with safe handling of missing/empty CSVs.")