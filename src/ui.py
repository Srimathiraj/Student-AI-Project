import streamlit as st
import pathlib
import streamlit.components.v1 as components


def header(title: str = "Student Performance System", subtitle: str | None = None):
    """Render header using Streamlit primitives (no raw HTML blocks)."""
    col1, col2 = st.columns([0.06, 1])
    with col1:
        try:
            st.image("assets/logo.svg", width=48)
        except Exception:
            st.empty()
    with col2:
        st.title(title)
        if subtitle:
            st.caption(subtitle)


def footer():
    """Compact footer using Streamlit primitives."""
    st.write("")
    st.caption("v0.1")



def kpi_card(title: str, value, delta: float | None = None, bg: str | None = None):
    """Render a KPI using Streamlit's built-in metric for safety."""
    try:
        st.metric(label=title, value=value, delta=(None if delta is None else f"+{delta}"))
    except Exception:
        st.write(f"{title}: {value}")


def apply_styles():
    # Inject theme CSS: prefer to use src/styles.css if available for full theming
    css_path = pathlib.Path(__file__).parent / "styles.css"
    if css_path.exists():
        try:
            txt = css_path.read_text(encoding="utf-8")
            st.markdown(f"<style>{txt}</style>", unsafe_allow_html=True)
        except Exception:
            # fallback small CSS
            st.markdown(
                """
                <style>
                :root { --accent: #00C2A8; --muted: #9ca3af; }
                .stApp {font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial;}
                .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {color:var(--accent)}
                .kpi-card {margin-bottom: 8px}
                </style>
                """,
                unsafe_allow_html=True,
            )
    else:
        # minimal fallback styles
        st.markdown(
            """
            <style>
            :root { --accent: #00C2A8; --muted: #9ca3af; }
            .stApp {font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial;}
            .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {color:var(--accent)}
            .kpi-card {margin-bottom: 8px}
            </style>
            """,
            unsafe_allow_html=True,
        )


# --- UI COMPONENTS ---

def login_card(form_key="login_form", title="Student Performance Monitoring System"):
    """Renders a centered login card and returns (username, password, role, submitted)"""
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        # Render a compact card header as a single, self-contained markup block (no unclosed tags)
        st.markdown(f"<div class='card-accent' style='padding:24px;border-radius:12px;box-shadow: 0 12px 40px rgba(2,6,23,0.6);'><h2 style='margin:6px 0; color:var(--accent)'>{title}</h2></div>", unsafe_allow_html=True)
        with st.form(form_key):
            username = st.text_input("Username", key=f"{form_key}_user")
            password = st.text_input("Password", type="password", key=f"{form_key}_pw")
            role = st.selectbox("Select Role", ["Student", "Faculty"], key=f"{form_key}_role")
            submitted = st.form_submit_button("Login")

    return username, password, role, submitted


def risk_badge(level):
    """Return an HTML colored badge for risk level"""
    color = "#06b6d4"  # default teal for low
    text = str(level)
    if isinstance(level, str):
        v = level.lower()
        if "high" in v or "danger" in v:
            color = "#ef4444"
        elif "medium" in v or "moderate" in v:
            color = "#f97316"
        elif "low" in v or "good" in v:
            color = "#10b981"
    badge = f"<span style='display:inline-block;padding:6px 10px;border-radius:8px;background:{color};color:#fff;font-weight:700'>{text}</span>"
    st.markdown(badge, unsafe_allow_html=True)


def student_overview_card(name, score=None, grade=None, attendance=None, study_hours=None, sleep_hours=None):
    # build a compact card with main metrics
    score_display = f"{score}%" if score is not None else "N/A"
    grade_display = grade if grade is not None else "N/A"
    st.markdown(
        f"""
        <div class='card-accent' style='padding:18px;border-radius:12px; display:flex; gap:14px; align-items:center;'>
            <div style='flex:0 0 110px; background: linear-gradient(90deg,#0ea5a9,#7c3aed); padding:12px; border-radius:10px; text-align:center'>
                <div style='font-size:14px;color:rgba(255,255,255,0.85)'>Predicted</div>
                <div style='font-size:28px;font-weight:800;margin-top:6px;color:white'>{score_display}</div>
                <div style='font-size:12px;color:rgba(255,255,255,0.9);margin-top:6px'>{grade_display}</div>
            </div>
            <div style='flex:1'>
                <div style='display:flex;gap:12px;align-items:center'>
                    <div style='flex:1'>
                        <div style='color:var(--muted);font-size:12px'>Study Hrs</div>
                        <div style='font-weight:700'>{study_hours} hrs/day</div>
                    </div>
                    <div style='flex:1'>
                        <div style='color:var(--muted);font-size:12px'>Sleep</div>
                        <div style='font-weight:700'>{sleep_hours} hrs/night</div>
                    </div>
                    <div style='flex:1'>
                        <div style='color:var(--muted);font-size:12px'>Attendance</div>
                        <div style='font-weight:700'>{attendance}%</div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
