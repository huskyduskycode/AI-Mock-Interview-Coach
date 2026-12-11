import logging
import time
import streamlit as st
import os
from auth_service import signup_user, login_user, reset_password
from supabase_client import (
    create_supabase_client,
    create_authenticated_client,
    refresh_user_session
)
from utils.api_error_handler import get_api_error_message
from groq import APIError
from postgres_database import create_user_profile
from postgres_database import (
    create_postgres_interview,
    save_postgres_question,
    update_postgres_interview,
    update_postgres_question,
    get_postgres_asked_leetcode_ids
)
from database import (
    create_tables,
    save_user,
    get_interview_history
)
from utils.speech_to_text import get_voice_input
from utils.resume_parser import extract_text_from_pdf
from question_generator import generate_questions
from feedback_generator import evaluate_answer
from overall_feedback import generate_overall_feedback
from utils.skill_extractor import extract_skills
from utils.interview_question_builder import build_leetcode_questions
from utils.code_runner import run_python_code


# ---------------- PERFORMANCE LOGGING ----------------

logging.basicConfig(
    filename="performance.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ---------------- PAGE CONFIG ---------------- #

st.set_page_config(
    page_title="AI Mock Interview Coach",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


create_tables()

# ---------------- UI STYLING ---------------- #

st.markdown("""
<style>

    /* =====================================================
       MAIN APP
       ===================================================== */

    .stApp {
        background-color: #0b1120;
        color: #f8fafc;
    }

    .block-container {
        max-width: 1350px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }


    /* =====================================================
       STREAMLIT TOP HEADER
       ===================================================== */

    [data-testid="stHeader"] {
        background-color: #0b1120 !important;
    }

    [data-testid="stToolbar"] {
        color: #f8fafc !important;
    }

    [data-testid="stToolbar"] button {
        color: #f8fafc !important;
    }


    /* =====================================================
       HERO
       ===================================================== */

    .main-title {
        font-size: 38px;
        font-weight: 750;
        color: #f8fafc !important;
        line-height: 1.2;
        margin-bottom: 8px;
    }

    .main-subtitle {
        font-size: 17px;
        color: #94a3b8 !important;
        margin-bottom: 28px;
    }

    /* =====================================================
      HERO CARD
      ===================================================== */

    .hero-card {
        position: relative;
        min-height: 300px;
        overflow: hidden;

        background:
            radial-gradient(
                circle at 82% 45%,
                rgba(79, 70, 229, 0.22),
                transparent 30%
            ),
            linear-gradient(
                135deg,
                #111827,
                #0f172a
            );

        border: 1px solid #263653;
        border-radius: 22px;

        padding: 32px 35px;
        margin-bottom: 25px;

        box-shadow:
            0 10px 35px rgba(0, 0, 0, 0.28);
    }


    /* =====================================================
       HERO CONTENT
       ===================================================== */

    .hero-content {
        position: relative;
        z-index: 2;
        width: 62%;
    }

    .hero-badge {
        display: inline-block;

        background: #1e1b4b;
        border: 1px solid #4338ca;

        color: #a5b4fc !important;

        padding: 7px 14px;
        border-radius: 20px;

        font-size: 13px;
        font-weight: 600;

        margin-bottom: 15px;
    }

    .hero-title {
        font-size: 40px;
        font-weight: 800;
        line-height: 1.12;

        color: #f8fafc !important;

        margin-bottom: 12px;
    }

    .hero-title span {
        background: linear-gradient(
            90deg,
            #818cf8,
            #a855f7
        );

        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .hero-subtitle {
        color: #94a3b8 !important;

        font-size: 16px;
        line-height: 1.6;

        margin-bottom: 22px;
    }


    /* =====================================================
    HERO FEATURES
    ===================================================== */

    .hero-features {
        display: flex;
        gap: 12px;
    }

    .hero-feature {
        display: flex;
        align-items: center;
        gap: 9px;

        background: rgba(15, 23, 42, 0.8);

        border: 1px solid #263653;

        border-radius: 12px;

        padding: 10px 13px;

        min-width: 135px;
    }

    .hero-feature b {
        display: block;

        color: #f8fafc !important;

        font-size: 12px;
    }

    .hero-feature span {
        display: block;

        color: #94a3b8 !important;

        font-size: 11px;
    }

    .feature-icon {
        font-size: 20px;
    }


    /* =====================================================
       ROBOT
       ===================================================== */

    .hero-robot {
        position: absolute;

        right: 35px;
        top: 20px;

        width: 330px;
        height: 250px;

        display: flex;
        justify-content: center;
        align-items: center;
    }

    .robot-glow {
        position: absolute;

        width: 240px;
        height: 240px;

        border-radius: 50%;

        background:
            radial-gradient(
                circle,
                rgba(59, 130, 246, 0.22),
                transparent 65%
            );
    }

    .robot-face {
        position: relative;
        z-index: 2;
        font-size: 145px;
        filter:
            drop-shadow(0 0 15px rgba(59, 130, 246, 0.6))
            drop-shadow(0 0 35px rgba(139, 92, 246, 0.3));
    }

    .robot-message {
        position: absolute;

        top: 15px;
        left: 0;

        background: #111827;

        border: 1px solid #38bdf8;

        color: #f8fafc !important;

        padding: 10px 15px;

        border-radius: 12px;

        font-size: 12px;
        line-height: 1.4;

        box-shadow:
            0 0 18px rgba(56, 189, 248, 0.15);
    }
    /* =====================================================
       CARDS
       ===================================================== */

    .custom-card {
        background-color: #111827;
        border: 1px solid #263653;
        border-radius: 18px;
        padding: 25px;
        margin-bottom: 22px;
        box-shadow: 0 4px 18px rgba(0, 0, 0, 0.25);
    }

    .section-title {
        font-size: 21px;
        font-weight: 700;
        color: #f8fafc !important;
        margin-bottom: 18px;
    }


    /* =====================================================
       HEADINGS
       ===================================================== */

    h1, h2, h3, h4, h5, h6 {
        color: #f8fafc !important;
    }


    /* =====================================================
       NORMAL TEXT
       ===================================================== */

    .stMarkdown,
    .stMarkdown p,
    .stMarkdown span {
        color: #cbd5e1;
    }

    p {
        color: #cbd5e1;
    }


    /* =====================================================
       TEXT INPUT
       ===================================================== */

    .stTextInput label {
        color: #e2e8f0 !important;
        font-weight: 600 !important;
    }

    .stTextInput input {
        background-color: #0f172a !important;
        color: #f8fafc !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
    }

    .stTextInput input:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 1px #6366f1 !important;
    }

    .stTextInput input::placeholder {
        color: #64748b !important;
    }


    /* =====================================================
       TEXT AREA / CODE EDITOR
       ===================================================== */

    .stTextArea label {
        color: #e2e8f0 !important;
        font-weight: 600 !important;
    }

    .stTextArea textarea {
        background-color: #0f172a !important;
        color: #f8fafc !important;
        border: 1px solid #334155 !important;
        border-radius: 12px !important;
    }

    .stTextArea textarea:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 1px #6366f1 !important;
    }

    .stTextArea textarea::placeholder {
        color: #64748b !important;
    }


    /* =====================================================
       SELECT BOX
       ===================================================== */

    .stSelectbox label {
        color: #e2e8f0 !important;
        font-weight: 600 !important;
    }

    .stSelectbox [data-baseweb="select"] {
        background-color: #0f172a !important;
        border-radius: 10px !important;
        border: 1px solid #334155 !important;
    }

    .stSelectbox [data-baseweb="select"] * {
        color: #f8fafc !important;
    }

    /* Dropdown menu */

    [data-baseweb="popover"] {
        background-color: #111827 !important;
    }

    [role="option"] {
        background-color: #111827 !important;
        color: #f8fafc !important;
    }

    [role="option"]:hover {
        background-color: #1e293b !important;
    }


    /* =====================================================
       FILE UPLOADER
       ===================================================== */

    [data-testid="stFileUploader"] {
        background-color: #0f172a !important;
        border: 1px solid #334155 !important;
        border-radius: 14px !important;
        padding: 10px !important;
    }

    [data-testid="stFileUploader"] * {
        color: #cbd5e1 !important;
    }


    /* =====================================================
       BUTTONS
       ===================================================== */

    .stButton > button {
        background-color: #1e293b !important;
        color: #f8fafc !important;
        border: 1px solid #475569 !important;
        border-radius: 10px !important;
        font-weight: 650 !important;
        min-height: 42px;
    }

    .stButton > button:hover {
        background-color: #312e81 !important;
        color: #ffffff !important;
        border-color: #6366f1 !important;
    }


    /* =====================================================
       METRIC CARDS
       ===================================================== */

    [data-testid="stMetric"] {
        background-color: #111827 !important;
        border: 1px solid #263653 !important;
        border-radius: 16px !important;
        padding: 18px !important;
        box-shadow: 0 3px 15px rgba(0, 0, 0, 0.22);
    }

    [data-testid="stMetricLabel"] {
        color: #94a3b8 !important;
    }

    [data-testid="stMetricValue"] {
        color: #f8fafc !important;
    }


    /* =====================================================
       CHECKBOX
       ===================================================== */

    .stCheckbox {
        padding-top: 8px;
        padding-bottom: 8px;
    }

    .stCheckbox label {
        color: #e2e8f0 !important;
        font-weight: 600 !important;
    }


    /* =====================================================
       SIDEBAR
       ===================================================== */

    section[data-testid="stSidebar"] {
        background-color: #0f172a !important;
        border-right: 1px solid #1e293b;
    }

    section[data-testid="stSidebar"] * {
        color: #cbd5e1;
    }

    .sidebar-title {
        font-size: 21px;
        font-weight: 750;
        color: #f8fafc !important;
        padding-bottom: 10px;
    }

    .sidebar-section {
        font-size: 16px;
        font-weight: 700;
        color: #f8fafc !important;
        margin-top: 15px;
        margin-bottom: 10px;
    }


    /* =====================================================
       SIDEBAR LOGO
       ===================================================== */

    .sidebar-logo {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 6px;
    }

    .sidebar-logo-icon {
        font-size: 38px;
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 7px 9px;
    }

    .sidebar-title {
        font-size: 18px;
        font-weight: 750;
        color: #f8fafc !important;
        line-height: 1.15;
    }

    .sidebar-tagline {
        color: #94a3b8 !important;
        font-size: 13px;
        margin-top: 5px;
        margin-bottom: 12px;
    }


    /* =====================================================
       SIDEBAR NAVIGATION
       ===================================================== */

    .sidebar-nav {
        padding: 10px 12px;
        margin: 4px 0;
        border-radius: 10px;
        color: #cbd5e1 !important;
        font-size: 14px;
        font-weight: 550;
    }

    .sidebar-nav.active {
        background: linear-gradient(
            90deg,
            #4f46e5,
            #6366f1
        );
        color: #ffffff !important;
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.25);
    }

    .sidebar-nav:hover {
        background-color: #1e293b;
        color: #ffffff !important;
    }


    /* =====================================================
       SIDEBAR FEATURES
       ===================================================== */

    .sidebar-feature {
        padding: 8px 10px;
        margin: 2px 0;
        color: #94a3b8 !important;
        font-size: 13px;
    }

    .sidebar-feature:hover {
        color: #f8fafc !important;
    }


    /* =====================================================
       SIDEBAR SECTION
       ===================================================== */

    .sidebar-section {
        font-size: 14px;
        font-weight: 700;
        color: #f8fafc !important;
        margin-top: 14px;
        margin-bottom: 9px;
    }


    /* =====================================================
       SIDEBAR QUOTE
       ===================================================== */

    .sidebar-quote {
        background: #111827;
        border: 1px solid #263653;
        border-radius: 14px;
        padding: 16px;
        margin-top: 20px;
        color: #cbd5e1 !important;
        font-size: 13px;
        line-height: 1.5;
    }

    .quote-icon {
        font-size: 25px;
        color: #818cf8 !important;
        margin-bottom: 5px;
    }


    /* =====================================================
       SIDEBAR BUTTONS
       ===================================================== */

    section[data-testid="stSidebar"] .stButton > button {
        background-color: transparent !important;
        color: #cbd5e1 !important;
        border: 1px solid transparent !important;
        text-align: left !important;
    }

    section[data-testid="stSidebar"] .stButton > button:hover {
        background-color: #1e293b !important;
        color: #ffffff !important;
        border-color: #334155 !important;
    }


    /* =====================================================
       STREAMLIT BORDERED CONTAINERS
       ===================================================== */

    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #111827 !important;
        border: 1px solid #263653 !important;
        border-radius: 18px !important;
        padding: 8px 18px 18px 18px !important;
        box-shadow: 0 4px 18px rgba(0, 0, 0, 0.22);
        margin-bottom: 22px;
    }


    /* =====================================================
       CAPTION
       ===================================================== */

    .stCaption,
    [data-testid="stCaptionContainer"] {
        color: #94a3b8 !important;
    }


    /* =====================================================
       ALERTS
       ===================================================== */

    [data-testid="stAlert"] {
        border-radius: 12px !important;
    }


    /* =====================================================
       DIVIDERS
       ===================================================== */

    hr {
        border-color: #263653 !important;
    }


    /* =====================================================
       LINKS
       ===================================================== */

    a {
        color: #818cf8 !important;
    }


    /* =====================================================
       CODE BLOCKS
       ===================================================== */

    pre {
        background-color: #020617 !important;
        border: 1px solid #263653 !important;
        border-radius: 12px !important;
    }

    code {
        color: #e2e8f0 !important;
    }


    /* =====================================================
       EXPANDERS
       ===================================================== */

    [data-testid="stExpander"] {
        background-color: #111827 !important;
        border: 1px solid #263653 !important;
        border-radius: 14px !important;
    }

    [data-testid="stExpander"] summary {
        color: #f8fafc !important;
    }


    /* =====================================================
       SCROLLBAR
       ===================================================== */

    ::-webkit-scrollbar {
        width: 8px;
    }

    ::-webkit-scrollbar-track {
        background: #0b1120;
    }

    ::-webkit-scrollbar-thumb {
        background: #334155;
        border-radius: 10px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: #475569;
    }

</style>
""", unsafe_allow_html=True)
# =========================================================
# SESSION STATE
# Initialize BEFORE sidebar because sidebar uses token data
# =========================================================

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "auth_user_id" not in st.session_state:
    st.session_state.auth_user_id = None

if "auth_email" not in st.session_state:
    st.session_state.auth_email = None

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "refresh_token" not in st.session_state:
    st.session_state.refresh_token = None


if "interview_id" not in st.session_state:
    st.session_state.interview_id = None

if "questions" not in st.session_state:
    st.session_state.questions = []

if "leetcode_questions" not in st.session_state:
    st.session_state.leetcode_questions = []

if "current_question" not in st.session_state:
    st.session_state.current_question = 0

if "answers" not in st.session_state:
    st.session_state.answers = []

if "feedbacks" not in st.session_state:
    st.session_state.feedbacks = []

if "submitted" not in st.session_state:
    st.session_state.submitted = False

if "code_output" not in st.session_state:
    st.session_state.code_output = None

if "voice_answer" not in st.session_state:
    st.session_state.voice_answer = ""

if "overall_feedback" not in st.session_state:
    st.session_state.overall_feedback = ""


# ---------------- TOKEN USAGE ---------------- #

if "input_tokens" not in st.session_state:
    st.session_state.input_tokens = 0

if "output_tokens" not in st.session_state:
    st.session_state.output_tokens = 0

if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = 0


# ---------------- ANSWER EVALUATION TOKENS ---------------- #

if "feedback_input_tokens" not in st.session_state:
    st.session_state.feedback_input_tokens = 0

if "feedback_output_tokens" not in st.session_state:
    st.session_state.feedback_output_tokens = 0

if "feedback_total_tokens" not in st.session_state:
    st.session_state.feedback_total_tokens = 0


# ---------------- OVERALL FEEDBACK TOKENS ---------------- #

if "overall_input_tokens" not in st.session_state:
    st.session_state.overall_input_tokens = 0

if "overall_output_tokens" not in st.session_state:
    st.session_state.overall_output_tokens = 0

if "overall_total_tokens" not in st.session_state:
    st.session_state.overall_total_tokens = 0


# ---------------- FINAL TOKENS ---------------- #

if "final_input_tokens" not in st.session_state:
    st.session_state.final_input_tokens = 0

if "final_output_tokens" not in st.session_state:
    st.session_state.final_output_tokens = 0

if "final_total_tokens" not in st.session_state:
    st.session_state.final_total_tokens = 0


# =========================================================
# AUTHENTICATION
# =========================================================


# ==========================================
# PASSWORD RECOVERY: VERIFY RESET LINK
# ==========================================

if "password_recovery" not in st.session_state:
    st.session_state.password_recovery = False

recovery_code = st.query_params.get("code")

if recovery_code and not st.session_state.password_recovery:

    try:
        recovery_client = create_supabase_client()

        response = recovery_client.auth.exchange_code_for_session(
            recovery_code
        )

        if response.user and response.session:

            st.session_state.password_recovery = True

            st.session_state.auth_user_id = str(
                response.user.id
            )

            st.session_state.auth_email = response.user.email

            st.session_state.access_token = (
                response.session.access_token
            )

            st.session_state.refresh_token = (
                response.session.refresh_token
            )

            del st.query_params["code"]

            st.rerun()

    except Exception as e:

        st.error(
            "Password recovery link is invalid or expired. "
            "Please request a fresh reset email."
        )

        st.query_params.clear()
        st.stop()

# ==========================================
# PASSWORD RECOVERY: SET NEW PASSWORD
# ==========================================

if st.session_state.get("password_recovery", False):

    st.title("🔐 Create New Password")
    st.write("Enter your new password below.")

    new_password = st.text_input(
        "New Password",
        type="password",
        key="new_password"
    )

    confirm_new_password = st.text_input(
        "Confirm New Password",
        type="password",
        key="confirm_new_password"
    )

    if st.button("Update Password", use_container_width=True):

        if not new_password or not confirm_new_password:
            st.warning("Please fill both password fields.")

        elif new_password != confirm_new_password:
            st.error("Passwords do not match.")

        elif len(new_password) < 6:
            st.warning("Password must be at least 6 characters.")

        else:
            try:
                recovery_client = create_authenticated_client(
                    st.session_state.access_token,
                    st.session_state.refresh_token
                )

                recovery_client.auth.update_user({
                    "password": new_password
                })

                recovery_client.auth.sign_out()

                st.session_state.password_recovery = False
                st.session_state.auth_user_id = None
                st.session_state.auth_email = None

                st.success(
                    "Password updated successfully! Please login "
                    "using your new password."
                )

                st.rerun()

            except Exception:
                st.error(
                    "Password update failed. Please try requesting "
                    "a new reset link."
                )

    st.stop()

if not st.session_state.auth_user_id:

    
    st.markdown("""
    

<style>
/* ===== LOGIN PAGE BACKGROUND ===== */

[data-testid="stAppViewContainer"] {
    background:
        linear-gradient(
            120deg,
            rgba(3, 15, 38, 0.82),
            rgba(5, 30, 65, 0.58),
            rgba(2, 13, 32, 0.78)
        ),
        url("https://images.unsplash.com/photo-1497366754035-f200968a6e72?auto=format&fit=crop&w=1920&q=85")
        center center / cover no-repeat fixed !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

/* ===== PAGE SPACING ===== */

.block-container {
    max-width: 1100px !important;
    padding-top: 3rem !important;
}

/* ===== MAIN HEADING ===== */

h1 {
    color: #ffffff !important;
    text-align: center !important;
    font-size: 42px !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
}

h2, h3 {
    color: #e2eaff !important;
    text-align: center !important;
}

/* ===== WELCOME TEXT ===== */

.stApp p {
    color: #d5e4fa;
}

/* ===== GLASS LOGIN CARD ===== */

[data-testid="stTabs"] {
    max-width: 570px;
    margin: 25px auto 0 auto !important;
    padding: 25px !important;
    background: rgba(5, 22, 48, 0.82) !important;
    border: 1px solid rgba(80, 180, 255, 0.45) !important;
    border-radius: 22px !important;
    box-shadow: 0 12px 45px rgba(0, 0, 0, 0.45);
}

/* ===== TAB LABELS ===== */

[data-testid="stTabs"] button {
    color: #dbeafe !important;
    font-size: 16px !important;
    font-weight: 600 !important;
}

/* ===== INPUT FIELDS ===== */

[data-testid="stTextInput"] input {
    background: rgba(15, 38, 72, 0.85) !important;
    color: #ffffff !important;
    border: 1px solid #34577e !important;
    border-radius: 12px !important;
    min-height: 48px !important;
}

[data-testid="stTextInput"] input:focus {
    border: 1px solid #20baff !important;
    box-shadow: 0 0 0 2px rgba(32, 186, 255, 0.15) !important;
}

[data-testid="stTextInput"] label {
    color: #e5efff !important;
    font-weight: 600 !important;
}

/* ===== BUTTONS ===== */

.stButton > button {
    background: linear-gradient(90deg, #08b9ed, #0758ed) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 12px !important;
    min-height: 48px !important;
    font-size: 16px !important;
    font-weight: 700 !important;
    transition: 0.2s ease-in-out;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #079bd4, #0646c7) !important;
    border: 1px solid #54caff !important;
    transform: translateY(-1px);
}

/* ===== ALERTS ===== */

[data-testid="stAlert"] {
    border-radius: 12px !important;
}
</style>

    """, unsafe_allow_html=True)


    st.title("🤖 AI Mock Interview Coach")
    st.subheader("Welcome! Please login or create an account.")

    login_tab, signup_tab = st.tabs(["Login", "Sign Up"])

    # ---------------- LOGIN ----------------
    with login_tab:

        login_email = st.text_input(
            "Email",
            key="login_email"
        )

        login_password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", use_container_width=True):

            if not login_email or not login_password:
                st.warning("Please enter email and password.")

            else:
                try:
                    response = login_user(
                        login_email,
                        login_password
                    )

                    if response.user and response.session:

                        st.session_state.auth_user_id = str(
                            response.user.id
                        )

                        st.session_state.auth_email = (
                            response.user.email
                        )

                        # Store authentication tokens
                        st.session_state.access_token = (
                            response.session.access_token
                        )

                        st.session_state.refresh_token = (
                            response.session.refresh_token
                        )

                        st.success("Login successful!")
                        st.rerun()

                    else:
                        st.error("Login session could not be created.")

                except Exception as e:
                    st.error(f"Login failed: {e}")


        # ---------------- FORGOT PASSWORD ----------------

        if st.button("Forgot Password?", use_container_width=True):

            if not login_email:
                st.warning("Please enter your registered email first.")

            else:
                try:
                    reset_password(login_email.strip())

                    st.success(
                        "If an account exists with this email, "
                        "a password reset link has been sent. "
                        "Please check your inbox."
                    )

                except Exception as e:
                    st.error(f"Password reset failed: {e}")
    # ---------------- SIGNUP ----------------

    with signup_tab:

        signup_email = st.text_input(
            "Email",
            key="signup_email"
        )

        signup_password = st.text_input(
            "Password",
            type="password",
            key="signup_password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            key="confirm_password"
        )

        if st.button("Create Account", use_container_width=True):

            if not signup_email or not signup_password:
                st.warning("Please fill all required fields.")

            elif signup_password != confirm_password:
                st.error("Passwords do not match.")

            elif len(signup_password) < 6:
                st.warning("Password must be at least 6 characters.")

            else:
                try:
                    response = signup_user(
                        signup_email,
                        signup_password
                    )

                    if response.user and not response.session:
                        st.success(
                            "Account created! Please verify your email "
                            "and then login."
                        )

                    elif response.user and response.session:

                        st.session_state.auth_user_id = str(
                            response.user.id
                        )

                        st.session_state.auth_email = response.user.email

                        st.session_state.access_token = (
                            response.session.access_token
                        )

                        st.session_state.refresh_token = (
                            response.session.refresh_token
                        )

                        st.success("Account created successfully!")
                        st.rerun()

                except Exception as e:
                    st.error(f"Signup failed: {e}")

    st.stop()

# ==========================================
# AUTHENTICATED SUPABASE CLIENT
# ==========================================

user_client = create_authenticated_client(
    st.session_state.access_token,
    st.session_state.refresh_token
)

current_session = user_client.auth.get_session()

if current_session:
    st.session_state.access_token = current_session.access_token
    st.session_state.refresh_token = current_session.refresh_token
# ==========================================
# LOGOUT
# ==========================================


# ==========================================
# LOGOUT
# ==========================================

if st.button("Logout", key="logout_button"):

    try:
        access_token = st.session_state.get("access_token")
        refresh_token = st.session_state.get("refresh_token")

        if access_token and refresh_token:
            user_client = create_authenticated_client(
                access_token,
                refresh_token
            )
            user_client.auth.sign_out()

    except Exception as e:
        st.warning(f"Server logout issue: {e}")

    finally:
        st.session_state.clear()
        st.rerun()

# =========================================================
# HERO SECTION
# =========================================================

st.markdown("""
<div class="hero-card">
<div class="hero-content">

<div class="hero-badge">
🚀 Your AI Interview Partner
</div>

<div class="hero-title">
Welcome to <span>AI Mock</span><br>
Interview Coach 👋
</div>

<div class="hero-subtitle">
Your personalized AI-powered interview practice platform.
<br>
Practice smarter. Improve faster. Succeed sooner.
</div>

<div class="hero-features">

<div class="hero-feature">
<div class="feature-icon">⚡</div>
<div>
<b>AI-Powered</b>
<span>Questions</span>
</div>
</div>

<div class="hero-feature">
<div class="feature-icon">💬</div>
<div>
<b>Real-time</b>
<span>Feedback</span>
</div>
</div>

<div class="hero-feature">
<div class="feature-icon">💻</div>
<div>
<b>Practice</b>
<span>Coding</span>
</div>
</div>

<div class="hero-feature">
<div class="feature-icon">📊</div>
<div>
<b>Track</b>
<span>Progress</span>
</div>
</div>

</div>
</div>

<div class="hero-robot">

<div class="robot-glow"></div>

<div class="robot-face">
🤖
</div>

<div class="robot-message">
Let's crack your<br>
next interview! 🚀
</div>

</div>

</div>
""", unsafe_allow_html=True)



# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    # Logo / App Name
    st.markdown(
        """
        <div class="sidebar-logo">
            <div class="sidebar-logo-icon">🤖</div>
            <div>
                <div class="sidebar-title">AI Mock</div>
                <div class="sidebar-title">Interview Coach</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-tagline">Practice • Improve • Succeed</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    # Navigation
    st.markdown(
        '<div class="sidebar-section">Navigation</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-nav active">🏠 &nbsp; Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-nav">🎤 &nbsp; Interview</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-nav">🕘 &nbsp; History</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-nav">📈 &nbsp; Analytics</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-nav">⚙️ &nbsp; Settings</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    # Features
    st.markdown(
        '<div class="sidebar-section">✨ Features</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-feature">📄 &nbsp; Resume Analysis</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-feature">🤖 &nbsp; AI Question Generation</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-feature">💻 &nbsp; LeetCode Challenges</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-feature">🎤 &nbsp; Voice Answers</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-feature">🧠 &nbsp; AI Feedback</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-feature">📊 &nbsp; Interview Report</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    # AI Usage
    st.markdown(
        '<div class="sidebar-section">🔥 AI Usage</div>',
        unsafe_allow_html=True
    )

    current_tokens = st.session_state.get("total_tokens", 0)

    st.caption("LLM Token Usage")

    st.progress(
        min(current_tokens / 10000, 1.0)
    )

    st.caption(
        f"{current_tokens:,} / 10,000 tokens"
    )

    # Quote card
    st.markdown(
        """
        <div class="sidebar-quote">
            <div class="quote-icon">❝</div>
            <div>
                Better preparation today,
                a brighter tomorrow!
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

# =========================================================
# CANDIDATE INFORMATION
# =========================================================

with st.container(border=True):

    st.markdown(
        '<div class="section-title">👤 Candidate Information</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        name = st.text_input(
            "👤 Name",
            placeholder="Enter your name"
        )

    with col2:
        email = st.text_input(
            "📧 Email",
            value=st.session_state.auth_email or "",
            disabled=True
        )

    with col3:
        level = st.selectbox(
            "🎯 Interview Level",
            ["Beginner", "Intermediate", "Advanced"]
        )

    with col4:
        interview_type = st.selectbox(
            "💼 Interview Type",
            ["Technical", "HR", "Behavioral", "Mixed"]
        )

    allow_external_questions = st.checkbox(
        "Allow questions outside my resume",
        value=True,
        help="If enabled, the interview may include general questions "
             "that are not directly mentioned in your resume."
    )


# =========================================================
# RESUME UPLOAD
# =========================================================

with st.container(border=True):

    st.markdown(
        '<div class="section-title">📄 Upload Your Resume</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Upload your latest resume in PDF format. "
        "We'll use it to personalize your interview."
    )

    uploaded_file = st.file_uploader(
        "Upload your Resume (PDF only)",
        type=["pdf"]
    )



# ---------------- GENERATE QUESTIONS ---------------- #

if uploaded_file is not None:

    st.success("✅ Resume uploaded successfully!")

    if st.button("Generate Interview Questions"):

        # Save uploaded resume locally
        os.makedirs("uploaded_files", exist_ok=True)
        with open("uploaded_files/resume.pdf", "wb") as f:
            f.write(uploaded_file.getbuffer())

        # Save user into SQLite
        user_id = save_user(
            name,
            email,
            uploaded_file.name,
            st.session_state.auth_user_id
        )

        

        # Save user profile in Supabase PostgreSQL
        create_user_profile(
            user_client,
                st.session_state.auth_user_id,
                name,
                email,
                uploaded_file.name
        )

        # Store SQLite user_id in session
        st.session_state.user_id = user_id

        # Extract resume text
        resume_text = extract_text_from_pdf(
            "uploaded_files/resume.pdf"
        )

        # Reset token usage for new interview
        st.session_state.input_tokens = 0
        st.session_state.output_tokens = 0
        st.session_state.total_tokens = 0

        st.session_state.feedback_input_tokens = 0
        st.session_state.feedback_output_tokens = 0
        st.session_state.feedback_total_tokens = 0

        st.session_state.overall_input_tokens = 0
        st.session_state.overall_output_tokens = 0
        st.session_state.overall_total_tokens = 0
        # Generate questions and extract skills
        try:
            # Measure question generation time
            question_start = time.perf_counter()

            questions, token_usage = generate_questions(
                resume_text,
                level,
                interview_type,
                allow_external_questions=allow_external_questions,
                return_usage=True
            )

            question_time = time.perf_counter() - question_start

            logging.info(
                "Question Generation completed in %.2f seconds",
                question_time
            )

            # Measure resume skill extraction time
            skills_start = time.perf_counter()

            skills = extract_skills(resume_text)

            skills_time = time.perf_counter() - skills_start

            logging.info(
                "Resume Skill Extraction completed in %.2f seconds",
                skills_time
            )

        except APIError as e:
            logging.error(
                "Groq API error during question generation or skill extraction: %s",
                e
            )
            st.error(get_api_error_message(e))
            st.stop()
        # ---------------- LEETCODE QUESTIONS ----------------

        # Get previously asked LeetCode problems from PostgreSQL
        already_asked = get_postgres_asked_leetcode_ids(
            user_client,
            st.session_state.auth_user_id
        )

        # Select 4 relevant and new LeetCode questions
        leetcode_questions = build_leetcode_questions(
            skills=skills,
            level=level,
            number_of_questions=4,
            excluded_problem_ids=already_asked
        )

        st.session_state.leetcode_questions = leetcode_questions
        # Select 4 relevant and new LeetCode questions
        leetcode_questions = build_leetcode_questions(
            skills=skills,
            level=level,
            number_of_questions=4,
            excluded_problem_ids=already_asked
        )

        st.session_state.leetcode_questions = leetcode_questions

        # Store token usage in session
        st.session_state.input_tokens = token_usage["input_tokens"]
        st.session_state.output_tokens = token_usage["output_tokens"]
        st.session_state.total_tokens = token_usage["total_tokens"]

        # Create interview in PostgreSQL
        interview_id = create_postgres_interview(
            user_client,
            st.session_state.auth_user_id,
            None,
            None,
            input_tokens=st.session_state.input_tokens,
            output_tokens=st.session_state.output_tokens,
            total_tokens=st.session_state.total_tokens
        )

        # Store PostgreSQL interview_id in session
        st.session_state.interview_id = interview_id
        st.session_state.postgres_questions_saved = False

        # ---------------- BUILD FINAL INTERVIEW ----------------

        question_list = []

        # Add LLM-generated questions
        for q in questions.split("\n"):
            if q.strip() != "":
                question_list.append({
                    "type": "normal",
                    "question": q
                })

        # Add real LeetCode questions
        for lc_question in st.session_state.leetcode_questions:
            question_list.append({
                "type": "leetcode",
                "question": lc_question
            })

        st.session_state.questions = question_list

        st.session_state.current_question = 0
        st.session_state.answers = []
        st.session_state.feedbacks = []
        st.session_state.submitted = False
        st.session_state.voice_answer = ""
        st.session_state.overall_feedback = ""

      
      

# ---------------- SHOW QUESTIONS ---------------- #

if (
    len(st.session_state.questions) > 0
    and st.session_state.overall_feedback == ""
):
    # ---------------- TOKEN USAGE ----------------
    
    st.subheader("📊 LLM Token Usage")


    # Question generation tokens
    st.markdown("### 🔹 Question Generation")


    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
          "Input Tokens",
           st.session_state.input_tokens
        )

    with col2:
        st.metric(
         "Output Tokens",
         st.session_state.output_tokens
        )

    with col3:
        st.metric(
            "Total Tokens",
            st.session_state.total_tokens
        )

    # Answer evaluation tokens
    st.markdown("### 🔹 Answer Evaluation")

    col4, col5, col6 = st.columns(3)

    with col4:
       st.metric(
           "Input Tokens",
           st.session_state.feedback_input_tokens
        )

    with col5:
       st.metric(
           "Output Tokens",
           st.session_state.feedback_output_tokens
        )

    with col6:
       st.metric(
           "Total Tokens",
           st.session_state.feedback_total_tokens
    )


    # Complete running total
    current_input_tokens = (
        st.session_state.input_tokens
        + st.session_state.feedback_input_tokens
    )

    current_output_tokens = (
        st.session_state.output_tokens
        + st.session_state.feedback_output_tokens
    )

    current_total_tokens = (
        st.session_state.total_tokens
        + st.session_state.feedback_total_tokens
    )


    st.markdown("### 🔥 Running Total")

    col7, col8, col9 = st.columns(3)

    with col7:
        st.metric(
            "Total Input Tokens",
            current_input_tokens
        )

    with col8:
        st.metric(
            "Total Output Tokens",
            current_output_tokens
    )

    with col9:
        st.metric(
            "Total Tokens",
            current_total_tokens
    )    



    st.subheader(
         f"Question {st.session_state.current_question + 1} "
         f"of {len(st.session_state.questions)}"
    )

    current_item = st.session_state.questions[
    st.session_state.current_question
    ]


    # ==========================================
    # NORMAL QUESTION
    # ==========================================

    if current_item["type"] == "normal":

        question = current_item["question"]

        st.write(question)

        # ---------------- VOICE INPUT ----------------

        st.subheader("🎤 Voice Answer")

        voice_text = get_voice_input()

        if voice_text:

            st.success("✅ Voice converted to text")

            st.session_state.voice_answer = voice_text

        # ---------------- TEXT ANSWER ----------------
    

        answer = st.text_area(
            "💻 Your Python Code / Answer",
            value=st.session_state.voice_answer,
            height=300,
            placeholder="""Write your Python solution or answer here...

        Example:

        def solution():
            print("Hello")
        """
        )
         # ---------------- RUN CODE ----------------
        if st.button("▶ Run Code"):

            if answer.strip() == "":
                st.warning("Please write your code first.")

            else:
                result = run_python_code(answer)

                st.session_state.code_output = result

                if result["success"]:

                    st.success("✅ Code executed successfully!")

                    st.code(
                        result["output"]
                        if result["output"]
                        else "Program executed successfully with no output."
                    )

                else:

                    st.error("❌ Code execution failed.")

                    st.code(result["error"])

    # ==========================================
    # LEETCODE QUESTION
    # ==========================================

    elif current_item["type"] == "leetcode":

        leetcode_question = current_item["question"]

        st.subheader(
            f"💻 {leetcode_question['title']}"
        )

        st.write(
            f"**Difficulty:** "
            f"{leetcode_question['difficulty']}"
        )

        st.write(
            f"**Topics:** "
            f"{', '.join(leetcode_question['topics'])}"
        )

        st.markdown("### Problem")

        st.write(
            leetcode_question["description"]
        )

        # ---------------- EXAMPLES ----------------

        if leetcode_question.get("examples"):

            st.markdown("### Examples")

            for example in leetcode_question["examples"]:

                st.markdown(
                    f"**Example {example['example_num']}**"
                )

                st.code(
                    example["example_text"]
                )


        # ---------------- CONSTRAINTS ----------------

        if leetcode_question.get("constraints"):

            st.markdown("### Constraints")

            for constraint in leetcode_question["constraints"]:

                st.write(f"• {constraint}")

        # ---------------- CODE EDITOR ----------------        

        answer = st.text_area(
            "💻 Your Python Code",
            height=300,
            placeholder="""Write your Python solution here...

Example:

def solution():
    # your code
    pass
"""
       )  

        # ---------------- RUN CODE ----------------

        if st.button("▶ Run Code"):

            if answer.strip() == "":
                st.warning("Please write your code first.")

            else:

                result = run_python_code(answer)

                st.session_state.code_output = result

                if result["success"]:

                    st.success("✅ Code executed successfully!")

                    st.code(
                        result["output"]
                        if result["output"]
                        else "Program executed successfully with no output."
                    )

                else:

                    st.error("❌ Code execution failed.")

                    st.code(result["error"])
    

    if not st.session_state.submitted and st.button("Submit Answer"):

        if answer.strip() == "":

            st.warning("Please enter your answer.")

        else:
            # ---------------- AI ANSWER EVALUATION ----------------

            try:
                if current_item["type"] == "normal":

                    feedback, token_usage = evaluate_answer(
                        question,
                        answer,
                        return_usage=True
                    )

                else:

                    feedback, token_usage = evaluate_answer(
                        leetcode_question["description"],
                        answer,
                        return_usage=True
                    )

            except APIError as e:
                st.error(get_api_error_message(e))
                st.stop()
            # ---------------- SAVE ANSWER IN POSTGRESQL ----------------

            if current_item["type"] == "normal":
                question_text = current_item["question"]
                leetcode_problem_id = None

            else:
                question_text = (
                    leetcode_question["title"]
                    + "\n"
                    + leetcode_question["description"]
                )
                leetcode_problem_id = None

            try:
                saved_question_id = save_postgres_question(
                    client=user_client,
                    interview_id=st.session_state.interview_id,
                    question=question_text,
                    answer=answer,
                    feedback=feedback,
                    score=None,
                    leetcode_problem_id=leetcode_problem_id
                )
            except Exception as e:
                st.error(f"PostgreSQL save failed: {e}")
                st.stop()

            # ---------------- TOKEN USAGE ----------------

            st.session_state.feedback_input_tokens += (
                token_usage["input_tokens"]
            )

            st.session_state.feedback_output_tokens += (
                token_usage["output_tokens"]
            )

            st.session_state.feedback_total_tokens += (
                token_usage["total_tokens"]
            )

            # ---------------- UPDATE SESSION ----------------

            st.session_state.answers.append(answer)
            st.session_state.feedbacks.append(feedback)

            st.session_state.submitted = True

            st.success("✅ Answer Submitted!")

            st.rerun()



          
    if st.session_state.submitted:

        st.subheader("🤖 AI Feedback")

        st.write(
            st.session_state.feedbacks[
                st.session_state.current_question
            ]
        )

        if st.button("Next Question"):

            # Not the last question
            if (
                st.session_state.current_question
                < len(st.session_state.questions) - 1
            ):

                st.session_state.current_question += 1
                st.session_state.submitted = False
                st.session_state.voice_answer = ""

                st.rerun()

            # Last question
            else:
                # ---------------- PREPARE COMPACT INTERVIEW ----------------

                interview_parts = []

                for i in range(len(st.session_state.questions)):

                    question_item = st.session_state.questions[i]

                    question_text = (
                        question_item["question"]
                        if isinstance(question_item, dict)
                        else question_item
                    )

                    answer = st.session_state.answers[i]
                    feedback = st.session_state.feedbacks[i]

                    interview_parts.append(f"""
Question: {str(question_text)[:300]}

Candidate Answer: {str(answer)[:600]}

Individual Feedback: {str(feedback)[:250]}
""")

                interview = "\n".join(interview_parts)


                # ---------------- GENERATE OVERALL FEEDBACK ----------------

                try:
                    overall, overall_token_usage = generate_overall_feedback(
                        interview,
                        return_usage=True
                    )

                except APIError as e:
                    st.error(get_api_error_message(e))
                    st.stop()

                # Store overall feedback token usage
                st.session_state.overall_input_tokens = overall_token_usage["input_tokens"]
                st.session_state.overall_output_tokens = overall_token_usage["output_tokens"]
                st.session_state.overall_total_tokens = overall_token_usage["total_tokens"]

                
                # ---------------- COMPLETE INTERVIEW TOKEN USAGE ----------------

                final_input_tokens = (
                    st.session_state.input_tokens
                    + st.session_state.feedback_input_tokens
                    + st.session_state.overall_input_tokens
                )

                final_output_tokens = (
                    st.session_state.output_tokens
                    + st.session_state.feedback_output_tokens
                    + st.session_state.overall_output_tokens
                )

                final_total_tokens = (
                    st.session_state.total_tokens
                    + st.session_state.feedback_total_tokens
                    + st.session_state.overall_total_tokens
                )

                st.session_state.final_input_tokens = final_input_tokens
                st.session_state.final_output_tokens = final_output_tokens
                st.session_state.final_total_tokens = final_total_tokens

                update_postgres_interview(
                    user_client,
                    st.session_state.interview_id,
                    None,
                    overall,
                    input_tokens=final_input_tokens,
                    output_tokens=final_output_tokens,
                    total_tokens=final_total_tokens
                )

                st.session_state.overall_feedback = overall

                st.rerun()