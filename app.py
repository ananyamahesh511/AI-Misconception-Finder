import html
import streamlit as st

from modules.evaluator import evaluate_explanation

from modules.database import (
    initialize_database,
    register_student,
    login_student,
    save_evaluation,
    update_evaluation,
    get_all_evaluations,
    get_student_statistics
)


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AI Misconception Finder",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_database()


# =========================================================
# CUSTOM CSS
# Ocean blue palette
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --navy: #123047;
    --ink: #18394D;
    --body: #3F5A6B;
    --muted: #6D8290;
    --paper: #F2F7F9;
    --white: #FFFFFF;
    --border: #D8E5EA;
    --border-strong: #BCD0D8;
    --accent: #247CA0;
    --accent-soft: #E9F3F7;
    --accent-dark: #1C6987;
    --green: #2F7D68;
    --green-soft: #EAF5F1;
    --red: #A65B62;
    --red-soft: #FAEFF0;
    --amber: #94723A;
    --amber-soft: #FAF3E7;
    --blue: #397D9D;
    --blue-soft: #EBF4F8;
}

html, body, .stApp, .stMarkdown, p, li, label, input, textarea, button {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 100% 0%, rgba(36, 124, 160, 0.075), transparent 26rem),
        var(--paper) !important;
    color: var(--body);
    font-size: 17px;
}

.block-container {
    max-width: 1240px;
    padding-top: 2rem;
    padding-bottom: 3.5rem;
}

h1, h2, h3, h4 {
    color: var(--navy) !important;
    font-family: 'Inter', sans-serif !important;
    letter-spacing: -0.025em;
}
h1 { font-size: 2.25rem !important; font-weight: 750 !important; }
h2 { font-size: 1.75rem !important; font-weight: 700 !important; }
h3 { font-size: 1.32rem !important; font-weight: 700 !important; }
h4 { font-size: 1.08rem !important; }
p, li {
    color: var(--body);
    font-size: 1.02rem;
    line-height: 1.72;
}

/* Page header */
.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, #123047 0%, #247CA0 100%);
    border: 1px solid #123047;
    border-radius: 16px;
    padding: 30px 36px;
    margin-bottom: 30px;
    box-shadow: 0 12px 28px rgba(31, 42, 68, 0.12);
}
.hero h1 {
    color: #FFFFFF !important;
    font-size: 2.35rem !important;
    margin: 0;
}
.hero p {
    color: #DFE6F3 !important;
    font-size: 1.12rem !important;
    margin: 10px 0 0;
}

/* Authentication */
.auth-brand {
    min-height: 430px;
    height: 100%;
    border-radius: 16px;
    padding: 34px 32px;
    background: linear-gradient(145deg, #123047 0%, #247CA0 100%);
    color: white;
    box-shadow: 0 14px 34px rgba(31, 42, 68, 0.14);
}
.auth-brand .brand-mark {
    width: 52px;
    height: 52px;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid rgba(255,255,255,0.28);
    border-radius: 14px;
    background: rgba(255,255,255,0.10);
    font-size: 1.55rem;
    margin-bottom: 42px;
}
.auth-brand h2 {
    color: white !important;
    font-size: 2rem !important;
    line-height: 1.2;
    margin: 0 0 14px;
}
.auth-brand p {
    color: #DFE6F3 !important;
    font-size: 1.02rem;
    line-height: 1.75;
}
.auth-brand .brand-feature {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-top: 16px;
    color: #F5F7FB;
    font-size: 0.96rem;
    font-weight: 650;
}
.auth-brand .brand-feature span {
    width: 24px;
    height: 24px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: rgba(255,255,255,0.12);
}
.login-heading {
    text-align: center; color: var(--navy);
    font-size: 1.85rem; font-weight: 750; margin-bottom: 7px;
}
.login-caption {
    text-align: center; color: var(--muted);
    font-size: 1.02rem; margin-bottom: 24px;
}

/* Summary cards */
.metric-card {
    background: var(--white);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 20px 22px 22px;
    min-height: 138px;
    box-shadow: 0 7px 20px rgba(31, 42, 68, 0.045);
    border-top: 3px solid var(--accent);
}
.metric-purple { border-top-color: var(--accent); }
.metric-orange { border-top-color: var(--amber); }
.metric-green { border-top-color: var(--green); }
.metric-blue { border-top-color: var(--blue); }
.metric-icon {
    display: inline-flex;
    width: 38px;
    height: 38px;
    align-items: center;
    justify-content: center;
    border-radius: 10px;
    background: var(--accent-soft);
    margin-bottom: 10px;
    font-size: 1.15rem;
}
.metric-label {
    color: var(--muted);
    font-size: 0.92rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.055em;
}
.metric-value {
    color: var(--navy);
    font-size: 2.05rem;
    font-weight: 800;
    line-height: 1.15;
    margin-top: 8px;
    overflow-wrap: anywhere;
}

/* Status badges */
.badge {
    display: inline-block;
    padding: 5px 11px;
    border-radius: 999px;
    font-weight: 700;
    font-size: 0.88rem;
}
.badge-good { background: var(--green-soft); color: var(--green); }
.badge-ok { background: var(--amber-soft); color: var(--amber); }
.badge-low { background: var(--red-soft); color: var(--red); }
.badge-info { background: var(--accent-soft); color: var(--accent); }

/* Score bars */
.bar-row { margin: 18px 0; }
.bar-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 700;
    font-size: 1rem;
    color: var(--ink);
    margin-bottom: 9px;
}
.bar-track {
    background: #E9EDF4;
    border-radius: 999px;
    height: 10px;
    overflow: hidden;
}
.bar-fill { height: 100%; border-radius: 999px; }
.fill-good { background: #5F947B; }
.fill-ok { background: #B38A4D; }
.fill-low { background: #B96A73; }

/* Section headings */
.section-title {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 1.38rem;
    font-weight: 750;
    color: var(--navy);
    margin: 32px 0 12px;
}
.section-title .chip {
    width: 38px;
    height: 38px;
    border-radius: 11px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 1.05rem;
    background: var(--accent-soft);
}
.chip-green { background: var(--green-soft) !important; }
.chip-coral { background: var(--red-soft) !important; }
.chip-amber { background: var(--amber-soft) !important; }
.chip-sky, .chip-indigo { background: var(--accent-soft) !important; }

/* Feedback cards */
.info-card {
    padding: 18px 21px;
    border-radius: 12px;
    margin: 13px 0;
    border: 1px solid var(--border);
    border-left: 4px solid #AAB2C1;
    background: var(--white);
    box-shadow: 0 4px 14px rgba(31, 42, 68, 0.035);
}
.info-card h4 {
    margin: 0 0 8px;
    font-size: 1.05rem !important;
    font-weight: 750 !important;
}
.info-card p {
    margin: 0;
    line-height: 1.72;
    white-space: pre-line;
    font-size: 1rem;
    color: var(--body) !important;
}
.correct-card { background: #FBFDFC; border-left-color: #7A9D89; }
.correct-card h4 { color: var(--green) !important; }
.misconception-card { background: #FFFCFC; border-left-color: #C28B8B; }
.misconception-card h4 { color: var(--red) !important; }
.missing-card { background: #FFFDF9; border-left-color: #BBA477; }
.missing-card h4 { color: var(--amber) !important; }
.feedback-card { background: #FBFCFE; border-left-color: #8297AF; }
.feedback-card h4 { color: var(--blue) !important; }
.question-card { background: #FCFCFE; border-left-color: #8994B5; }
.question-card h4 { color: var(--accent) !important; }

/* Streamlit surfaces */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--white); border: 1px solid var(--border);
    border-radius: 14px;
    box-shadow: 0 5px 18px rgba(31, 42, 68, 0.04);
}
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #123047 0%, #1A4055 100%);
    border-right: 1px solid #123047;
    min-width: 230px;
}
section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 {
    color: #FFFFFF !important;
}
section[data-testid="stSidebar"] .stCaption,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] small {
    color: #CBD5E4 !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    padding: 10px 12px;
    border-radius: 9px;
    margin: 3px 0;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(255,255,255,0.08);
}
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"] {
    border: 1px solid transparent;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label p {
    color: #EAF0F8;
    font-weight: 650;
    font-size: 0.98rem;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: rgba(255,255,255,0.13);
    border-color: rgba(255,255,255,0.16);
}
section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.12);
}

/* Buttons */
.stButton > button, .stFormSubmitButton > button {
    min-height: 48px;
    background: var(--accent-dark);
    color: white !important;
    border: 1px solid var(--accent-dark);
    border-radius: 10px;
    padding: 10px 20px;
    box-shadow: 0 5px 12px rgba(28, 105, 135, 0.14);
    transition: background 0.15s ease, border-color 0.15s ease;
}
.stButton > button p, .stFormSubmitButton > button p {
    color: white !important;
    font-size: 1rem !important;
    font-weight: 700 !important;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    background: #155870;
    border-color: #155870;
    color: white !important;
    transform: none;
    box-shadow: 0 7px 16px rgba(28, 105, 135, 0.18);
}

/* Inputs */
.stTextInput input, .stTextArea textarea {
    background: white !important; color: var(--ink) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: 10px !important;
    font-size: 1.02rem !important;
    padding: 12px 14px !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(36, 124, 160, 0.12) !important;
}
.stTextInput input { min-height: 48px !important; }
.stTextArea textarea { min-height: 140px; }
.stTextInput label p, .stTextArea label p {
    color: var(--ink) !important;
    font-size: 1rem !important;
    font-weight: 700 !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] { gap: 8px; }
.stTabs [data-baseweb="tab"] {
    background: transparent;
    border-radius: 8px 8px 0 0;
    padding: 12px 20px;
}
.stTabs [data-baseweb="tab"] p {
    color: var(--muted);
    font-size: 1rem !important;
    font-weight: 700 !important;
}
.stTabs [aria-selected="true"] { background: var(--white) !important; }
.stTabs [aria-selected="true"] p { color: var(--navy) !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { background: var(--accent); }

/* Progress, expanders, forms */
.stProgress > div > div > div {
    background: #E8EDF5;
    height: 10px;
    border-radius: 999px;
}
.stProgress > div > div > div > div {
    background: var(--accent);
    border-radius: 999px;
}
div[data-testid="stExpander"] {
    background: white;
    border: 1px solid var(--border);
    border-radius: 12px;
    margin-bottom: 12px;
    box-shadow: 0 4px 14px rgba(31, 42, 68, 0.035);
}
div[data-testid="stExpander"] summary { padding: 15px 16px; }
div[data-testid="stExpander"] summary p {
    font-size: 1rem !important;
    font-weight: 700 !important;
    color: var(--ink);
}
div[data-testid="stMetric"] {
    background: white; border: 1px solid var(--border);
    border-radius: 12px; padding: 16px 18px;
}
div[data-testid="stMetricLabel"] p {
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--muted);
}
div[data-testid="stMetricValue"] {
    color: var(--navy);
    font-size: 1.75rem;
}
div[data-testid="stForm"] {
    background: white; border: 1px solid var(--border);
    border-radius: 14px; padding: 24px;
    box-shadow: 0 6px 18px rgba(31, 42, 68, 0.04);
}
div[data-testid="stAlert"] {
    border-radius: 10px;
    font-size: 1rem;
}
hr { border-color: var(--border); }
footer { visibility: hidden; }

@media (max-width: 700px) {
    .block-container { padding-top: 1rem; }
    .hero { padding: 20px; }
    .hero h1 { font-size: 1.65rem !important; }
    .hero p { font-size: 0.98rem !important; }
    .metric-card { min-height: 120px; padding: 16px; }
    .metric-value { font-size: 1.65rem; }
    .section-title { font-size: 1.18rem; }
    .section-title .chip { width: 34px; height: 34px; }
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# REUSABLE UI FUNCTIONS
# =========================================================

def safe(value):
    return html.escape(str(value))


def score_tone(score, maximum):
    """Return 'good', 'ok' or 'low' depending on score ratio."""

    try:
        ratio = float(score) / float(maximum)
    except (TypeError, ValueError, ZeroDivisionError):
        return "low"

    if ratio >= 0.7:
        return "good"

    if ratio >= 0.4:
        return "ok"

    return "low"


def score_emoji(score, maximum=10):

    return {"good": "🟢", "ok": "🟡", "low": "🔴"}[
        score_tone(score, maximum)
    ]


def show_hero(title, subtitle):

    st.markdown(
        f"""
        <div class="hero">
            <h1>{safe(title)}</h1>
            <p>{safe(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_metric(icon, label, value, style="metric-purple"):

    st.markdown(
        f"""
        <div class="metric-card {style}">
            <div class="metric-icon">{icon}</div>
            <div class="metric-label">{safe(label)}</div>
            <div class="metric-value">{safe(value)}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_section_title(icon, title, chip="chip-indigo"):

    st.markdown(
        f"""
        <div class="section-title">
            <span class="chip {chip}">{icon}</span>
            <span>{safe(title)}</span>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_info_card(title, content, style):

    st.markdown(
        f"""
        <div class="info-card {style}">
            <h4>{safe(title)}</h4>
            <p>{safe(content)}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_score_bar(label, score, maximum):

    tone = score_tone(score, maximum)
    percent = min(max(float(score) / maximum, 0), 1) * 100

    st.markdown(
        f"""
        <div class="bar-row">
            <div class="bar-head">
                <span>{safe(label)}</span>
                <span class="badge badge-{tone}">
                    {safe(score)} / {maximum}
                </span>
            </div>
            <div class="bar-track">
                <div class="bar-fill fill-{tone}"
                     style="width: {percent:.0f}%;"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def reset_current_evaluation():

    st.session_state.evaluation = None
    st.session_state.initial_evaluation = None
    st.session_state.topic = ""
    st.session_state.explanation = ""
    st.session_state.evaluation_id = None
    st.session_state.follow_up_history = []


def go_to_evaluation():

    reset_current_evaluation()
    st.session_state.navigation = "📝 New Evaluation"


def logout():

    reset_current_evaluation()
    st.session_state.logged_in = False
    st.session_state.student = None
    st.session_state.navigation = "🏠 Dashboard"


# =========================================================
# SESSION STATE
# =========================================================

defaults = {
    "logged_in": False,
    "student": None,
    "navigation": "🏠 Dashboard",
    "evaluation": None,
    "initial_evaluation": None,
    "topic": "",
    "explanation": "",
    "evaluation_id": None,
    "follow_up_history": [],
    "max_followups": 5
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# LOGIN AND REGISTRATION
# =========================================================

if not st.session_state.logged_in:

    show_hero(
        "🧠 AI Misconception Finder",
        "Understand concepts. Discover misconceptions. "
        "Improve your learning."
    )

    left, brand, form, right = st.columns([0.35, 1.15, 1.35, 0.35])

    with brand:
        st.markdown(
            """
            <div class="auth-brand">
                <div class="brand-mark">🧠</div>
                <h2>Learn with clarity.</h2>
                <p>Turn an explanation into actionable insight about what you understand—and what needs another look.</p>
                <div class="brand-feature"><span>✓</span> Concept-level evaluation</div>
                <div class="brand-feature"><span>✓</span> Adaptive follow-up questions</div>
                <div class="brand-feature"><span>✓</span> Personal learning history</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with form:

        st.markdown(
            '<div class="login-heading">Welcome, Student! 👋</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="login-caption">'
            'Sign in to continue your learning journey.'
            '</div>',
            unsafe_allow_html=True
        )

        with st.container(border=True):

            login_tab, register_tab = st.tabs(
                ["🔐 Login", "✨ Register"]
            )

            # LOGIN

            with login_tab:

                with st.form("login_form"):

                    email = st.text_input(
                        "Email address",
                        placeholder="Enter your email"
                    )

                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter your password"
                    )

                    login_submitted = st.form_submit_button(
                        "Login →",
                        use_container_width=True
                    )

                if login_submitted:

                    if not email.strip() or not password:

                        st.warning("Please enter email and password.")

                    else:

                        student = login_student(email, password)

                        if student:

                            st.session_state.logged_in = True
                            st.session_state.student = student

                            reset_current_evaluation()

                            st.session_state.navigation = "🏠 Dashboard"

                            st.rerun()

                        else:

                            st.error("Invalid email or password.")

            # REGISTRATION

            with register_tab:

                with st.form("register_form"):

                    name = st.text_input(
                        "Full name",
                        placeholder="Enter your full name"
                    )

                    new_email = st.text_input(
                        "Email address",
                        placeholder="Enter your email"
                    )

                    new_password = st.text_input(
                        "Create password",
                        type="password",
                        placeholder="At least 8 characters"
                    )

                    confirm_password = st.text_input(
                        "Confirm password",
                        type="password",
                        placeholder="Re-enter your password"
                    )

                    register_submitted = st.form_submit_button(
                        "Create Account →",
                        use_container_width=True
                    )

                if register_submitted:

                    if not all([
                        name.strip(),
                        new_email.strip(),
                        new_password,
                        confirm_password
                    ]):

                        st.warning("Please fill in all fields.")

                    elif new_password != confirm_password:

                        st.error("Passwords do not match.")

                    else:

                        success, message = register_student(
                            name,
                            new_email,
                            new_password
                        )

                        if success:

                            st.success(
                                "Account created successfully! "
                                "Please login."
                            )

                        else:

                            st.error(message)

    st.stop()


# =========================================================
# LOGGED-IN STUDENT
# =========================================================

student = st.session_state.student
student_id = student["id"]


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    st.markdown("## 🧠 AI Finder")

    st.caption("Your personal learning companion")

    st.divider()

    st.markdown("### 👤 Student Profile")

    initials = "".join(
        part[0].upper()
        for part in student["name"].split()
        if part
    )[:2]

    st.markdown(
        f"""
        <div style="
            display:flex;
            align-items:center;
            gap:12px;
            margin:6px 0 12px;
            padding:12px;
            background:white;
            border:1px solid #D8E5EA;
            border-radius:12px;
        ">
            <div style="
                width:42px;
                height:42px;
                border-radius:50%;
                display:flex;
                align-items:center;
                justify-content:center;
                background:#E9F3F7;
                color:#1C6987;
                font-size:15px;
                font-weight:800;
            ">{safe(initials)}</div>
            <div style="min-width:0;">
                <div style="
                    color:#18394D;
                    font-size:15px;
                    font-weight:750;
                    overflow-wrap:anywhere;
                ">{safe(student["name"])}</div>
                <div style="
                    color:#6D8290;
                    font-size:13px;
                    margin-top:2px;
                    overflow-wrap:anywhere;
                ">{safe(student["email"])}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    page = st.radio(
        "Explore",
        [
            "🏠 Dashboard",
            "📝 New Evaluation",
            "📚 My History"
        ],
        key="navigation"
    )

    st.divider()

    st.button(
        "🚪 Logout",
        use_container_width=True,
        on_click=logout
    )


# =========================================================
# DASHBOARD
# =========================================================

if page == "🏠 Dashboard":

    show_hero(
        f"Welcome back, {student['name']}! 👋",
        "Your learning journey, all in one place."
    )

    stats = get_student_statistics(student_id)
    history = get_all_evaluations(student_id)

    total = stats["total_evaluations"]
    average = stats["average_score"]

    latest_score = (
        history[0]["result"]["total_score"]
        if history else 0
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        show_metric(
            "📚",
            "Total Evaluations",
            total,
            "metric-purple"
        )

    with col2:

        show_metric(
            "⭐",
            "Average Score",
            f"{average}/10",
            "metric-orange"
        )

    with col3:

        show_metric(
            "🎯",
            "Latest Score",
            f"{latest_score}/10",
            "metric-green"
        )

    st.write("")

    show_section_title("🚀", "Ready to learn something new?", "chip-indigo")

    st.write(
        "Explain any academic concept in your own words. "
        "Your AI evaluator will identify correct concepts, "
        "misconceptions and missing information."
    )

    st.button(
        "✨ Start a New Evaluation",
        use_container_width=True,
        on_click=go_to_evaluation
    )

    st.divider()

    show_section_title("🕒", "Recent Evaluations", "chip-sky")

    if not history:

        st.info(
            "No evaluations yet. Start your first evaluation "
            "to see your progress here!"
        )

    else:

        for item in history[:5]:

            result = item["result"]

            with st.expander(
                f"{score_emoji(result['total_score'])} "
                f"{item['topic']} | "
                f"{result['total_score']}/10 | "
                f"{item['created_at']}"
            ):

                st.write("**Your explanation:**")
                st.write(item["explanation"])

                st.markdown(
                    f'**Understanding level:** '
                    f'<span class="badge badge-info">'
                    f'{safe(result["understanding_level"])}</span>',
                    unsafe_allow_html=True
                )

                st.info(result["feedback"])


# =========================================================
# NEW EVALUATION
# =========================================================

elif page == "📝 New Evaluation":

    show_hero(
        "📝 Evaluate Your Understanding",
        "Explain a concept in your own words. "
        "Let's discover how well you understand it!"
    )

    with st.form("explanation_form"):

        topic = st.text_input(
            "📌 Concept / Topic",
            placeholder="Example: Photosynthesis"
        )

        explanation = st.text_area(
            "✍️ Explain the concept in your own words",
            height=180,
            placeholder="Start writing your explanation here..."
        )

        submitted = st.form_submit_button(
            "🚀 Evaluate My Understanding",
            use_container_width=True
        )

    if submitted:

        if not topic.strip() or not explanation.strip():

            st.warning("Please enter both the topic and explanation.")

        else:

            with st.spinner("🧠 Analyzing your explanation..."):

                try:

                    result = evaluate_explanation(
                        topic.strip(),
                        explanation.strip()
                    )

                    evaluation_id = save_evaluation(
                        topic.strip(),
                        explanation.strip(),
                        result,
                        student_id
                    )

                    st.session_state.topic = topic.strip()
                    st.session_state.explanation = explanation.strip()

                    st.session_state.initial_evaluation = result
                    st.session_state.evaluation = result

                    st.session_state.evaluation_id = evaluation_id
                    st.session_state.follow_up_history = []

                    st.rerun()

                except Exception as error:

                    st.error(f"Evaluation failed: {error}")


    # =====================================================
    # DISPLAY EVALUATION RESULTS
    # =====================================================

    if st.session_state.evaluation:

        initial_result = st.session_state.initial_evaluation
        final_result = st.session_state.evaluation

        followup_history = st.session_state.follow_up_history
        followup_count = len(followup_history)

        current_score = float(final_result["total_score"])

        st.divider()

        show_section_title("📊", "Your Evaluation Results", "chip-indigo")

        st.markdown(
            f'Topic: <span class="badge badge-info">'
            f'{safe(st.session_state.topic)}</span>',
            unsafe_allow_html=True
        )

        st.write("")

        col1, col2, col3 = st.columns(3)

        with col1:

            show_metric(
                "🏆",
                "Initial Score",
                f"{initial_result['total_score']}/10",
                "metric-purple"
            )

        with col2:

            show_metric(
                "⭐",
                "Current Score",
                f"{current_score}/10",
                "metric-orange"
            )

        with col3:

            show_metric(
                "🎓",
                "Understanding Level",
                final_result["understanding_level"],
                "metric-green"
            )

        st.write("")

        # SCORE BREAKDOWN

        with st.container(border=True):

            st.markdown("### 📈 Score Breakdown")

            st.caption(
                "🟢 Strong   🟡 Getting there   🔴 Needs work"
            )

            score_labels = {
                "conceptual_correctness": (
                    "Conceptual Correctness", 4
                ),
                "completeness": ("Completeness", 2),
                "clarity": ("Clarity", 2),
                "application_reasoning": (
                    "Application & Reasoning", 2
                )
            }

            for key, (label, maximum) in score_labels.items():

                score = float(final_result["scores"][key])

                show_score_bar(label, score, maximum)

        # CORRECT CONCEPTS

        show_section_title("✅", "What You Got Right", "chip-green")

        correct_items = final_result["correct_statements"]

        if correct_items:

            for index, item in enumerate(correct_items, start=1):

                show_info_card(
                    f"✓ Correct Concept {index}",
                    item,
                    "correct-card"
                )

        else:

            st.info("No clearly correct statements identified.")

        # MISCONCEPTIONS

        show_section_title("❌", "Misconceptions Identified", "chip-coral")

        misconceptions = final_result["misconceptions"]

        if misconceptions:

            for index, item in enumerate(
                misconceptions,
                start=1
            ):

                show_info_card(
                    f"⚠️ Misconception {index}",
                    f"Your statement: {item['statement']}\n\n"
                    f"Correction: {item['correction']}",
                    "misconception-card"
                )

        else:

            show_info_card(
                "🎉 No Misconceptions Found",
                "Your explanation did not contain any "
                "specific misconceptions.",
                "correct-card"
            )

        # MISSING CONCEPTS

        show_section_title("📚", "Concepts You Missed", "chip-amber")

        missing_items = final_result["missing_concepts"]

        if missing_items:

            for index, item in enumerate(
                missing_items,
                start=1
            ):

                show_info_card(
                    f"💡 Missing Concept {index}",
                    item,
                    "missing-card"
                )

        else:

            show_info_card(
                "🌟 Great Coverage!",
                "No major missing concepts were identified.",
                "correct-card"
            )

        # FEEDBACK

        show_section_title("💬", "Personalized AI Feedback", "chip-sky")

        show_info_card(
            "Your Learning Feedback",
            final_result["feedback"],
            "feedback-card"
        )

        # =================================================
        # FOLLOW-UP ASSESSMENT
        # =================================================

        st.divider()

        show_section_title(
            "🎯",
            "Adaptive Follow-up Assessment",
            "chip-indigo"
        )

        st.caption(
            "Answer targeted questions to demonstrate "
            "your understanding."
        )

        st.markdown(
            f"**Questions answered: {followup_count}/"
            f"{st.session_state.max_followups}**"
        )

        st.progress(
            followup_count / st.session_state.max_followups
        )

        assessment = final_result["follow_up_assessment"]

        # DISPLAY FOLLOW-UP ANSWER SCORES

        if followup_count > 0:

            st.markdown("### 📝 Your Follow-up Results")

            for index, entry in enumerate(
                followup_history,
                start=1
            ):

                with st.expander(
                    f"{score_emoji(entry.get('score', 0))} "
                    f"Question {index} | "
                    f"{entry.get('score', 0)}/10 | "
                    f"{entry.get('status', 'Not assessed')}"
                ):

                    st.markdown("**Question:**")
                    st.write(entry["question"])

                    st.markdown("**Your Answer:**")
                    st.write(entry["answer"])

                    score_col, status_col = st.columns(2)

                    score_col.metric(
                        "Answer Score",
                        f"{entry.get('score', 0)}/10"
                    )

                    status_col.write("**Answer Status**")

                    status_col.write(
                        entry.get("status", "Not assessed")
                    )

                    if entry.get("evaluation"):

                        st.info(entry["evaluation"])

        # =================================================
        # STOPPING CONDITIONS
        # =================================================

        latest_status = assessment["status"]

        if followup_count > 0 and latest_status == "Correct":

            st.success(
                "🎉 Excellent! Your answer is correct. "
                "The adaptive assessment is complete!"
            )

        elif current_score > 7:

            st.success(
                "🏆 Your overall understanding score is above 7. "
                "The assessment is complete!"
            )

        elif followup_count >= st.session_state.max_followups:

            st.warning(
                "You have reached the maximum of five "
                "follow-up questions. Assessment completed."
            )

        elif final_result.get("follow_up_question"):

            st.markdown("### ❓ Your Next Question")

            show_info_card(
                "🧠 Think and Answer",
                final_result["follow_up_question"],
                "question-card"
            )

            with st.form(
                f"followup_form_"
                f"{st.session_state.evaluation_id}_"
                f"{followup_count}"
            ):

                follow_up_answer = st.text_area(
                    "✍️ Your Answer",
                    height=130,
                    placeholder="Write your answer here..."
                )

                followup_submitted = st.form_submit_button(
                    "Submit Answer",
                    use_container_width=True
                )

            if followup_submitted:

                if not follow_up_answer.strip():

                    st.warning("Please enter your answer.")

                else:

                    new_history = followup_history.copy()

                    new_history.append({
                        "question": final_result["follow_up_question"],
                        "answer": follow_up_answer.strip()
                    })

                    with st.spinner(
                        "🧠 Evaluating your answer..."
                    ):

                        try:

                            updated_result = evaluate_explanation(
                                st.session_state.topic,
                                st.session_state.explanation,
                                new_history,
                                st.session_state.initial_evaluation,
                                final_result
                            )

                            latest_assessment = (
                                updated_result["follow_up_assessment"]
                            )

                            new_history[-1]["score"] = (
                                latest_assessment["score"]
                            )

                            new_history[-1]["status"] = (
                                latest_assessment["status"]
                            )

                            new_history[-1]["evaluation"] = (
                                latest_assessment["evaluation"]
                            )

                            update_success = update_evaluation(
                                st.session_state.evaluation_id,
                                new_history,
                                updated_result,
                                student_id
                            )

                            if not update_success:

                                raise ValueError(
                                    "Could not update this evaluation."
                                )

                            st.session_state.follow_up_history = new_history
                            st.session_state.evaluation = updated_result

                            st.rerun()

                        except Exception as error:

                            st.error(
                                f"Follow-up evaluation failed: {error}"
                            )

        else:

            st.info(
                "No additional follow-up question was generated."
            )


# =========================================================
# MY HISTORY
# =========================================================

elif page == "📚 My History":

    show_hero(
        "📚 Your Learning History",
        "Revisit your evaluations, track your scores, "
        "and see how far you've progressed."
    )

    history = get_all_evaluations(student_id)

    if not history:

        st.info(
            "Your history is empty. Complete your first "
            "evaluation to see it here!"
        )

    else:

        col1, col2 = st.columns(2)

        average = get_student_statistics(
            student_id
        )["average_score"]

        with col1:

            show_metric(
                "📚",
                "Total Evaluations",
                len(history),
                "metric-purple"
            )

        with col2:

            show_metric(
                "⭐",
                "Average Score",
                f"{average}/10",
                "metric-orange"
            )

        st.divider()

        for item in history:

            result = item["result"]
            initial_result = item["initial_result"]
            followup_history = item["follow_up_history"]

            with st.expander(
                f"{score_emoji(result['total_score'])} "
                f"{item['topic']} | "
                f"{result['total_score']}/10 | "
                f"{item['created_at']}"
            ):

                st.markdown("### 📝 Original Explanation")

                st.write(item["explanation"])

                st.divider()

                score_col1, score_col2 = st.columns(2)

                if initial_result:

                    score_col1.metric(
                        "Initial Score",
                        f"{initial_result['total_score']}/10"
                    )

                score_col2.metric(
                    "Final Score",
                    f"{result['total_score']}/10"
                )

                st.markdown(
                    f'**Understanding Level:** '
                    f'<span class="badge badge-info">'
                    f'{safe(result["understanding_level"])}</span>',
                    unsafe_allow_html=True
                )

                st.divider()

                # CORRECT CONCEPTS

                st.markdown("### ✅ Correct Concepts")

                if result["correct_statements"]:

                    for concept in result["correct_statements"]:

                        show_info_card(
                            "✓ Correct",
                            concept,
                            "correct-card"
                        )

                else:

                    st.write(
                        "No specific correct statements recorded."
                    )

                # MISCONCEPTIONS

                st.markdown("### ❌ Misconceptions")

                if result["misconceptions"]:

                    for misconception in result["misconceptions"]:

                        show_info_card(
                            "⚠️ Misconception",
                            f"{misconception['statement']}\n\n"
                            f"Correction: {misconception['correction']}",
                            "misconception-card"
                        )

                else:

                    st.write(
                        "No specific misconceptions identified."
                    )

                # MISSING CONCEPTS

                st.markdown("### 📚 Missing Concepts")

                if result["missing_concepts"]:

                    for concept in result["missing_concepts"]:

                        show_info_card(
                            "💡 Missing Concept",
                            concept,
                            "missing-card"
                        )

                else:

                    st.write(
                        "No major missing concepts identified."
                    )

                # FOLLOW-UP HISTORY

                st.divider()

                st.markdown("### 🎯 Follow-up History")

                if followup_history:

                    for index, entry in enumerate(
                        followup_history,
                        start=1
                    ):

                        with st.expander(
                            f"{score_emoji(entry.get('score', 0))} "
                            f"Question {index} | "
                            f"{entry.get('score', 0)}/10 | "
                            f"{entry.get('status', 'Not assessed')}"
                        ):

                            st.markdown("**Question:**")
                            st.write(entry["question"])

                            st.markdown("**Your Answer:**")
                            st.write(entry["answer"])

                            st.metric(
                                "Answer Score",
                                f"{entry.get('score', 0)}/10"
                            )

                            st.write(
                                "**Status:**",
                                entry.get("status", "Not assessed")
                            )

                            if entry.get("evaluation"):

                                st.info(entry["evaluation"])

                else:

                    st.write("No follow-up questions answered.")

                # FEEDBACK

                st.markdown("### 💬 Final Feedback")

                show_info_card(
                    "AI Feedback",
                    result["feedback"],
                    "feedback-card"
                )
