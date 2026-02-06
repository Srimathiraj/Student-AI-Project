import streamlit as st
import pandas as pd
from src.ui import header, footer, apply_styles, login_card, student_overview_card, risk_badge, kpi_card

# -------------------- PAGE SETUP --------------------
st.set_page_config(page_title="Student Performance System", layout="wide", page_icon=":bar_chart:")
header()
apply_styles()

# -------------------- SESSION STATE --------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "role" not in st.session_state:
    st.session_state.role = None

# -------------------- DUMMY USERS --------------------
STUDENT_CREDENTIALS = {"student": "1234"}
FACULTY_CREDENTIALS = {"faculty": "admin123"}

# -------------------- LOGIN FUNCTION --------------------
def login(username, password, role):
    if role == "Student":
        if username in STUDENT_CREDENTIALS and STUDENT_CREDENTIALS[username] == password:
            st.session_state.logged_in = True
            st.session_state.role = "Student"
            st.session_state.username = username
    elif role == "Faculty":
        if username in FACULTY_CREDENTIALS and FACULTY_CREDENTIALS[username] == password:
            st.session_state.logged_in = True
            st.session_state.role = "Faculty"
            st.session_state.username = username

# -------------------- LOGOUT FUNCTION --------------------
def logout():
    st.session_state.logged_in = False
    st.session_state.role = None
    if "username" in st.session_state:
        del st.session_state["username"]
    st.rerun()

# -------------------- LOGIN PAGE --------------------
if not st.session_state.logged_in:
    username, password, role, submitted = login_card()
    if submitted:
        login(username, password, role)
        if st.session_state.logged_in:
            st.success(f"Logged in as {st.session_state.role}")
            st.rerun()
        else:
            st.error("Invalid credentials")

# -------------------- STUDENT DASHBOARD --------------------
elif st.session_state.role == "Student":
    st.title("👨‍🎓 Student Dashboard")

    # Inputs + Overview columns
    left, right = st.columns([2, 3])
    with left:
        st.subheader("Enter your details to predict performance")
        name = st.text_input("Student Name", value=st.session_state.get("username", ""))
        study_hours = st.slider("Study Hours per Day", 0, 12, 2)
        attendance = st.slider("Attendance %", 0, 100, 75)
        sleep = st.slider("Sleep Hours", 0, 12, 7)
        previous_marks = st.slider("Previous Marks", 0, 100, 60)
        internet = st.slider("Internet Usage Hours", 0, 12, 3)

        if st.button("Predict Performance"):
            score = (study_hours * 5) + (attendance * 0.3) + (sleep * 2) + (previous_marks * 0.4) - (internet * 2)
            score = max(0, min(100, score))
            if score >= 75:
                grade = "A"
            elif score >= 60:
                grade = "B"
            elif score >= 40:
                grade = "C"
            else:
                grade = "D"

            st.session_state.last_prediction = {"score": round(score, 2), "grade": grade, "attendance": attendance, "study_hours": study_hours, "sleep": sleep}
            st.success(f"Predicted Score: {score:.2f} — Grade: {grade}")

    with right:
        pred = st.session_state.get("last_prediction", None)
        if pred:
            score = pred.get("score", "—")
            grade = pred.get("grade", "—")
            attendance_p = pred.get("attendance", "—")
            study = pred.get("study_hours", "—")
            sleep_p = pred.get("sleep", "—")

            # Hero card HTML rendered with f-string for safe interpolation
            st.markdown(f"""
            <div class='dashboard-hero'>
                <div class='hero-left'>
                    <div class='hero-card'>
                        <div style='display:flex;justify-content:space-between;align-items:center'>
                            <div>
                                <div style='color:var(--muted);font-size:14px'>Welcome back,</div>
                                <div style='font-size:22px;font-weight:800'>{name}</div>
                            </div>
                            <div style='text-align:right'>
                                <div style='color:var(--muted);font-size:12px'>Predicted Score</div>
                                <div class='hero-score'>{score}</div>
                                <div style='margin-top:8px'><span class='risk-badge {"risk-low" if score>=60 else ("risk-medium" if score>=40 else "risk-high")}'>{"Low" if score>=60 else ("Medium" if score>=40 else "High")} Risk</span></div>
                            </div>
                        </div>
                        <div class='stat-row' style='margin-top:12px'>
                            <div class='stat-card'>
                                <div class='label'>Study Hours</div>
                                <div class='value'>{study} hrs/day</div>
                            </div>
                            <div class='stat-card'>
                                <div class='label'>Sleep</div>
                                <div class='value'>{sleep_p} hrs/night</div>
                            </div>
                            <div class='stat-card'>
                                <div class='label'>Attendance</div>
                                <div class='value'>{attendance_p}%</div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.subheader("Performance Trend")
            hist = [score - 8, score - 4, score - 1, score]
            st.line_chart(hist)

            st.subheader("Suggestions")
            s = []
            if pred['study_hours'] < 2:
                s.append("Increase daily study hours to 2-3 hrs")
            if pred['sleep'] < 6:
                s.append("Target 7-8 hrs sleep for better retention")
            if pred['attendance'] < 75:
                s.append("Improve attendance — attend extra classes if needed")
            for i in s:
                st.markdown(f"- {i}")
        else:
            st.info("Make a prediction to see an overview here.")

    st.markdown("---")
    st.button("🚪 Logout", on_click=logout)

# -------------------- FACULTY DASHBOARD --------------------
elif st.session_state.role == "Faculty":
    st.title("🧑‍🏫 Faculty Dashboard")
    st.write("Welcome Faculty! You can monitor student performance trends.")

    avg_score = 68.8
    top_score = 91
    at_risk = 2

    col1, col2, col3 = st.columns(3)
    with col1:
        kpi_card("Average Class Score", f"{avg_score}%", bg="linear-gradient(135deg,#06b6d4,#7c3aed)")
    with col2:
        kpi_card("Top Performer", f"{top_score}%", bg="linear-gradient(135deg,#34d399,#06b6d4)")
    with col3:
        kpi_card("Students At Risk", at_risk, bg="linear-gradient(135deg,#ef4444,#f97316)")

    st.caption("Demo dashboard – future version will integrate real-time student database.")

    if at_risk > 0:
        st.warning(f"{at_risk} students need academic attention ⚠️")

    # Performance Chart
    data = pd.DataFrame({
        "Subjects": ["Math", "Science", "English", "Computer Science", "Tamil"],
        "Average Score": [72, 65, 70, 80, 58]
    })

    st.subheader("📊 Subject-wise Performance")
    st.bar_chart(data.set_index("Subjects"))

    st.markdown("---")
    st.button("🚪 Logout", on_click=logout)
