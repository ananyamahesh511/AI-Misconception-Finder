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
# Palette:
#   Indigo  #4F46E5  (brand / primary)
#   Violet  #7C3AED  (accent)
#   Sky     #0EA5E9  (info / feedback)
#   Mint    #10B981  (correct / good)
#   Amber   #F59E0B  (missing / medium)
#   Coral   #F43F5E  (misconception / low)
#   Ink     #1E1B4B  (text)
# Fonts: Fredoka (headings), Plus Jakarta Sans (body)
# =========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --indigo: #4F46E5;
    --indigo-dark: #3730A3;
    --violet: #7C3AED;
    --sky: #0EA5E9;
    --mint: #10B981;
    --mint-dark: #047857;
    --amber: #F59E0B;
    --amber-dark: #B45309;
    --coral: #F43F5E;
    --coral-dark: #BE123C;
    --ink: #1E1B4B;
    --body: #312E51;
    --muted: #6B6A8A;
    --border: #E3E1F5;
}

/* ---------- Fonts (kept off <span> so icons still render) ---------- */

html, body, .stApp, .stMarkdown, p, li, label, input, textarea, button {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

h1, h2, h3, h4 {
    font-family: 'Fredoka', sans-serif !important;
    color: var(--ink) !important;
    letter-spacing: 0.1px;
}

h1 { font-size: 38px !important; font-weight: 700 !important; }
h2 { font-size: 30px !important; font-weight: 600 !important; }
h3 { font-size: 23px !important; font-weight: 600 !important; }

p, li {
    font-size: 17px;
    line-height: 1.7;
    color: var(--body);
}

/* ---------- App background ---------- */

.stApp {
    background:
        radial-gradient(circle at 0% 0%, #E0E7FF 0, transparent 32%),
        radial-gradient(circle at 100% 8%, #FCE7F3 0, transparent 30%),
        radial-gradient(circle at 90% 95%, #D1FAE5 0, transparent 28%),
        #F7F7FF !important;
    color: var(--body);
}

.block-container {
    max-width: 1300px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* ---------- Hero ---------- */

.hero {
    background: linear-gradient(120deg, #4F46E5 0%, #7C3AED 55%, #EC4899 100%);
    padding: 40px 46px;
    border-radius: 26px;
    margin-bottom: 28px;
    box-shadow: 0 14px 34px rgba(79, 70, 229, 0.28);
}

.hero h1 {
    color: #FFFFFF !important;
    font-size: 40px !important;
    margin: 0;
}

.hero p {
    color: #FFFFFF !important;
    font-size: 19px !important;
    margin: 12px 0 0 0;
    opacity: 0.95;
}

/* ---------- Login ---------- */

.login-heading {
    text-align: center;
    font-family: 'Fredoka', sans-serif;
    color: var(--indigo-dark);
    font-size: 32px;
    font-weight: 600;
    margin-bottom: 6px;
}

.login-caption {
    text-align: center;
    color: var(--muted);
    font-size: 17px;
    margin-bottom: 22px;
}

/* ---------- Metric cards (solid colour, white text) ---------- */

.metric-card {
    border-radius: 22px;
    padding: 24px 26px;
    min-height: 150px;
    color: #FFFFFF;
    box-shadow: 0 10px 24px rgba(30, 27, 75, 0.16);
}

.metric-icon { font-size: 30px; }

.metric-label {
    color: #FFFFFF;
    font-size: 16px;
    font-weight: 700;
    margin-top: 8px;
    opacity: 0.95;
}

.metric-value {
    color: #FFFFFF;
    font-family: 'Fredoka', sans-serif;
    font-size: 36px;
    font-weight: 700;
    margin-top: 2px;
    overflow-wrap: anywhere;
}

.metric-purple { background: linear-gradient(135deg, #4F46E5, #7C3AED); }
.metric-blue   { background: linear-gradient(135deg, #0284C7, #0EA5E9); }
.metric-green  { background: linear-gradient(135deg, #047857, #10B981); }
.metric-orange { background: linear-gradient(135deg, #D97706, #F59E0B); }
.metric-pink   { background: linear-gradient(135deg, #BE185D, #F43F5E); }

/* ---------- Score tone badges ---------- */

.badge {
    display: inline-block;
    padding: 5px 14px;
    border-radius: 999px;
    font-weight: 800;
    font-size: 15px;
}

.badge-good { background: #D1FAE5; color: #065F46; }
.badge-ok   { background: #FEF3C7; color: #92400E; }
.badge-low  { background: #FFE4E6; color: #9F1239; }
.badge-info { background: #E0E7FF; color: #3730A3; }

/* ---------- Score breakdown bars ---------- */

.bar-row { margin: 16px 0; }

.bar-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 800;
    font-size: 17px;
    color: var(--ink);
    margin-bottom: 7px;
}

.bar-track {
    background: #ECEBFA;
    border-radius: 999px;
    height: 16px;
    overflow: hidden;
}

.bar-fill {
    height: 100%;
    border-radius: 999px;
}

.fill-good { background: linear-gradient(90deg, #34D399, #10B981); }
.fill-ok   { background: linear-gradient(90deg, #FCD34D, #F59E0B); }
.fill-low  { background: linear-gradient(90deg, #FB7185, #F43F5E); }

/* ---------- Section titles ---------- */

.section-title {
    display: flex;
    align-items: center;
    gap: 12px;
    font-family: 'Fredoka', sans-serif;
    font-size: 26px;
    font-weight: 600;
    color: var(--ink);
    margin: 34px 0 6px 0;
}

.section-title .chip {
    width: 42px;
    height: 42px;
    border-radius: 13px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
}

.chip-green  { background: #D1FAE5; }
.chip-coral  { background: #FFE4E6; }
.chip-amber  { background: #FEF3C7; }
.chip-sky    { background: #E0F2FE; }
.chip-indigo { background: #E0E7FF; }

/* ---------- Information cards ---------- */

.info-card {
    padding: 20px 24px;
    border-radius: 18px;
    margin: 14px 0;
    border-left: 8px solid transparent;
    box-shadow: 0 4px 14px rgba(30, 27, 75, 0.06);
}

.info-card h4 {
    font-family: 'Fredoka', sans-serif !important;
    margin: 0 0 10px 0;
    font-size: 20px !important;
    font-weight: 600 !important;
}

.info-card p {
    margin: 0;
    line-height: 1.8;
    white-space: pre-line;
    font-size: 17px;
    color: #1F1D3D !important;
}

.correct-card       { background: #ECFDF5; border-left-color: #10B981; }
.correct-card h4    { color: #047857 !important; }

.misconception-card    { background: #FFF1F2; border-left-color: #F43F5E; }
.misconception-card h4 { color: #BE123C !important; }

.missing-card       { background: #FFFBEB; border-left-color: #F59E0B; }
.missing-card h4    { color: #B45309 !important; }

.feedback-card      { background: #EFF6FF; border-left-color: #0EA5E9; }
.feedback-card h4   { color: #0369A1 !important; }

.question-card      { background: #F5F3FF; border-left-color: #7C3AED; }
.question-card h4   { color: #5B21B6 !important; }

/* ---------- Containers with border ---------- */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border-radius: 20px;
}

/* ---------- Sidebar ---------- */

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #EEF2FF 0%, #FFFFFF 45%);
    border-right: 1px solid var(--border);
}

section[data-testid="stSidebar"] h2 {
    color: var(--indigo) !important;
}

section[data-testid="stSidebar"] h3 {
    font-size: 19px !important;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    padding: 10px 14px;
    border-radius: 12px;
    transition: background 0.15s ease;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #E0E7FF;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label p {
    font-weight: 700;
    color: var(--ink);
}

/* ---------- Buttons ---------- */

.stButton > button,
.stFormSubmitButton > button {
    min-height: 52px;
    background: linear-gradient(110deg, #4F46E5, #7C3AED);
    color: #FFFFFF !important;
    border: none;
    border-radius: 14px;
    padding: 11px 22px;
    box-shadow: 0 6px 16px rgba(79, 70, 229, 0.30);
    transition: 0.15s ease;
}

.stButton > button p,
.stFormSubmitButton > button p {
    color: #FFFFFF !important;
    font-size: 17px !important;
    font-weight: 800 !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: linear-gradient(110deg, #3730A3, #6D28D9);
    color: #FFFFFF !important;
    transform: translateY(-2px);
    box-shadow: 0 10px 20px rgba(79, 70, 229, 0.36);
}

/* ---------- Inputs ---------- */

.stTextInput input,
.stTextArea textarea {
    background: #FFFFFF !important;
    color: var(--ink) !important;
    border: 2px solid #D4D2F0 !important;
    border-radius: 13px !important;
    font-size: 17px !important;
    padding: 12px 15px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: var(--indigo) !important;
    box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.18) !important;
}

.stTextInput input { min-height: 50px !important; }
.stTextArea textarea { min-height: 130px; }

.stTextInput label p,
.stTextArea label p {
    color: var(--ink) !important;
    font-size: 17px !important;
    font-weight: 800 !important;
}

/* ---------- Tabs ---------- */

.stTabs [data-baseweb="tab-list"] { gap: 12px; }

.stTabs [data-baseweb="tab"] {
    background: #EEF2FF;
    border-radius: 12px;
    padding: 12px 24px;
}

.stTabs [data-baseweb="tab"] p {
    color: var(--indigo-dark);
    font-size: 17px !important;
    font-weight: 800 !important;
}

.stTabs [aria-selected="true"] {
    background: var(--indigo) !important;
}

.stTabs [aria-selected="true"] p {
    color: #FFFFFF !important;
}

.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {
    display: none;
}

/* ---------- Progress bar (follow-up counter) ---------- */

.stProgress > div > div > div {
    background: #E0E7FF;
    height: 12px;
    border-radius: 999px;
}

.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #4F46E5, #EC4899);
    border-radius: 999px;
}

/* ---------- Expanders ---------- */

div[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1.5px solid var(--border);
    border-radius: 16px;
    margin-bottom: 12px;
    box-shadow: 0 3px 10px rgba(30, 27, 75, 0.05);
}

div[data-testid="stExpander"] summary {
    padding: 14px;
}

div[data-testid="stExpander"] summary p {
    font-size: 17px !important;
    font-weight: 800 !important;
    color: var(--ink);
}

/* ---------- st.metric ---------- */

div[data-testid="stMetric"] {
    background: #F5F3FF;
    border: 1.5px solid #DDD6FE;
    border-radius: 16px;
    padding: 14px 18px;
}

div[data-testid="stMetricLabel"] p {
    font-weight: 800;
    color: var(--indigo-dark);
}

div[data-testid="stMetricValue"] {
    font-family: 'Fredoka', sans-serif;
    color: var(--ink);
}

/* ---------- Forms ---------- */

div[data-testid="stForm"] {
    background: #FFFFFF;
    border: 2px solid #DDD6FE;
    border-radius: 20px;
    padding: 24px;
}

/* ---------- Alerts ---------- */

div[data-testid="stAlert"] {
    border-radius: 14px;
}

/* ---------- Misc ---------- */

hr { border-color: #E4E2F6; }

footer { visibility: hidden; }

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

    left, center, right = st.columns([0.65, 2.7, 0.65])

    with center:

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

    st.write(f"**{student['name']}**")
    st.caption(student["email"])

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
