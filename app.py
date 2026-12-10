
import os
import re
import json
import time
import sqlite3
import html
from datetime import date, timedelta

import streamlit as st
import fitz
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
from google import genai


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="LearnMate AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="collapsed"
)

load_dotenv()

DB_NAME = "learnmate.db"
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY) if API_KEY else None


# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>

:root {
    --bg: #080909;
    --panel: #111512;
    --panel2: #191f1a;
    --line: #303a30;
    --lime: #c6f34a;
    --white: #f5f7f2;
    --muted: #aeb7ad;
}

html, body, .stApp,
[data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
    color: var(--white) !important;
}

[data-testid="stHeader"] {
    background: #080909 !important;
}

.block-container {
    max-width: 1180px;
    padding-top: 1.5rem;
    padding-bottom: 4rem;
}

h1, h2, h3, h4, p, label {
    color: var(--white);
}

h1 {
    letter-spacing: -1.3px;
    font-weight: 750 !important;
}

[data-testid="stCaptionContainer"] {
    color: var(--muted) !important;
}

[data-testid="stSidebar"] {
    display: none !important;
}

/* BRAND */

.top-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 18px;
}

.brand-icon {
    width: 46px;
    height: 46px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--lime);
    color: #10130b !important;
    border-radius: 12px;
    font-size: 24px;
    font-weight: 900;
}

.brand-name {
    color: white !important;
    font-size: 21px;
    font-weight: 850;
}

.brand-tagline {
    color: #aeb7ad !important;
    font-size: 9px;
    letter-spacing: 2px;
    margin-top: 3px;
}

/* NAVIGATION */

.st-key-top_navigation [data-testid="stRadio"] > label {
    display: none !important;
}

.st-key-top_navigation [role="radiogroup"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: wrap !important;
    justify-content: center !important;
    gap: 9px !important;
    width: 100%;
    background: #101411;
    border: 1px solid #293229;
    border-radius: 18px;
    padding: 12px;
    margin: 4px 0 28px 0;
}

.st-key-top_navigation [role="radiogroup"] > label {
    background: #191f1a !important;
    color: #f5f7f2 !important;
    border: 1px solid #303a30 !important;
    border-radius: 13px !important;
    padding: 11px 17px !important;
    margin: 0 !important;
    cursor: pointer;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
}

.st-key-top_navigation [role="radiogroup"] > label:hover {
    border-color: var(--lime) !important;
    background: #222b1d !important;
}

.st-key-top_navigation [role="radiogroup"] > label:has(input:checked) {
    background: var(--lime) !important;
    border-color: var(--lime) !important;
    color: #10130b !important;
}

.st-key-top_navigation [role="radiogroup"] > label:has(input:checked) p,
.st-key-top_navigation [role="radiogroup"] > label:has(input:checked) span {
    color: #10130b !important;
    font-weight: 800 !important;
}

.st-key-top_navigation [role="radiogroup"] > label > div:first-child {
    display: none !important;
}

.st-key-top_navigation [role="radiogroup"] p {
    color: inherit !important;
    font-size: 13px !important;
    font-weight: 650 !important;
    margin: 0 !important;
}

/* HERO */

.hero {
    background:
        radial-gradient(circle at 85% 15%,
        rgba(198,243,74,.14), transparent 28%),
        linear-gradient(135deg, #151a16, #090b09);
    border: 1px solid #30382e;
    border-radius: 22px;
    padding: clamp(25px, 5vw, 55px);
    margin-bottom: 28px;
}

.eyebrow {
    color: var(--lime) !important;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 15px;
}

.hero h1 {
    color: white !important;
    font-size: clamp(32px, 5vw, 53px);
    line-height: 1.08;
    max-width: 750px;
}

.hero p {
    color: #aeb7ad !important;
    font-size: 15px;
    max-width: 620px;
    line-height: 1.7;
}

/* HEADINGS */

.kicker {
    color: var(--lime) !important;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.section-title {
    color: white !important;
    font-size: 25px;
    font-weight: 750;
    margin: 3px 0 12px 0;
}

/* CARDS */

.dark-card {
    background: linear-gradient(145deg, #171c18, #101310);
    border: 1px solid #2c342d;
    border-radius: 15px;
    padding: 21px;
    min-height: 130px;
}

.dark-card h3 {
    color: white !important;
    font-size: 18px;
}

.dark-card p {
    color: #aeb7ad !important;
    font-size: 13px;
    line-height: 1.6;
}

.lime-text {
    color: var(--lime) !important;
}

/* METRICS */

[data-testid="stMetric"] {
    background: #121713;
    border: 1px solid #303830;
    border-radius: 13px;
    padding: 17px;
}

[data-testid="stMetricLabel"] {
    color: #aeb7ad !important;
}

[data-testid="stMetricValue"] {
    color: var(--lime) !important;
}

/* BUTTONS */

.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
    background: var(--lime) !important;
    color: #10130b !important;
    border: 1px solid var(--lime) !important;
    border-radius: 999px !important;
    font-weight: 800 !important;
    padding: 9px 22px !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    background: #d7ff69 !important;
    color: #10130b !important;
}

/* INPUTS */

.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
[data-baseweb="select"] > div {
    background: #111512 !important;
    color: white !important;
    border: 1px solid #394139 !important;
    border-radius: 9px !important;
}

input::placeholder,
textarea::placeholder {
    color: #818b81 !important;
}

/* FILE UPLOADER */

[data-testid="stFileUploader"] {
    background: #111512;
    border: 1px dashed #718b3b;
    border-radius: 13px;
    padding: 12px;
}

[data-testid="stFileUploader"] * {
    color: white !important;
}

/* QUIZ QUESTIONS */

.quiz-question {
    background: #192017;
    border: 1px solid #40532d;
    border-left: 4px solid var(--lime);
    border-radius: 11px;
    padding: 16px;
    margin: 15px 0 10px;
    color: white !important;
    font-size: 16px;
    font-weight: 700;
    line-height: 1.5;
}

/* QUIZ OPTIONS */

[data-testid="stForm"] [data-testid="stRadio"] > label {
    display: none !important;
}

[data-testid="stForm"] [role="radiogroup"] {
    display: flex !important;
    flex-direction: column !important;
    align-items: stretch !important;
    gap: 8px !important;
}

[data-testid="stForm"] [role="radiogroup"] > label {
    background: #171c18 !important;
    border: 1px solid #343e34 !important;
    border-radius: 10px !important;
    padding: 10px 13px !important;
    margin: 0 !important;
    color: #f5f7f2 !important;
}

[data-testid="stForm"] [role="radiogroup"] > label:hover {
    border-color: var(--lime) !important;
    background: #20291b !important;
}

[data-testid="stForm"] [role="radiogroup"] > label p,
[data-testid="stForm"] [role="radiogroup"] > label span {
    color: #f5f7f2 !important;
    font-weight: 600 !important;
}

[data-testid="stForm"] [role="radio"] {
    border-color: var(--lime) !important;
}

[data-testid="stForm"] [role="radio"][aria-checked="true"] {
    background: var(--lime) !important;
    border-color: var(--lime) !important;
}

/* FLASHCARDS */

.flashcard {
    background:
        radial-gradient(circle at 80% 10%,
        rgba(198,243,74,.12), transparent 30%),
        #171c18;
    border: 1px solid #4a5d34;
    border-radius: 18px;
    padding: 40px 25px;
    text-align: center;
    min-height: 190px;
}

.flashcard .fc-label {
    color: var(--lime) !important;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
}

.flashcard h2 {
    color: white !important;
    font-size: 24px;
    margin-top: 18px;
}

/* PROGRESS */

[data-testid="stProgressBar"] > div > div {
    background: var(--lime) !important;
}

/* EXPANDERS AND ALERTS */

[data-testid="stExpander"] {
    background: #111512;
    border: 1px solid #303830;
    border-radius: 10px;
}

[data-testid="stAlert"] {
    background: #151a16;
    border: 1px solid #384431;
    color: white;
    border-radius: 10px;
}

/* TABLES */

[data-testid="stDataFrame"] {
    border: 1px solid #303830;
    border-radius: 10px;
}

hr {
    border-color: #293029 !important;
}

.footer {
    color: #707970 !important;
    text-align: center;
    font-size: 11px;
    padding: 25px 0;
}

footer {
    visibility: hidden;
}

/* MOBILE */

@media (max-width: 700px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .st-key-top_navigation [role="radiogroup"] {
        gap: 6px !important;
    }

    .st-key-top_navigation [role="radiogroup"] > label {
        padding: 8px 10px !important;
    }

    .st-key-top_navigation [role="radiogroup"] p {
        font-size: 11px !important;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# DATABASE
# =====================================================

def initialize_database():
    with sqlite3.connect(DB_NAME) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS quiz_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quiz_date TEXT,
                topic TEXT,
                score INTEGER,
                total INTEGER,
                difficulty TEXT
            )
        """)

        columns = {
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(quiz_history)"
            ).fetchall()
        }

        if "quiz_date" not in columns:
            conn.execute(
                "ALTER TABLE quiz_history ADD COLUMN quiz_date TEXT"
            )

        columns = {
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(quiz_history)"
            ).fetchall()
        }

        if "created_at" in columns:
            conn.execute("""
                UPDATE quiz_history
                SET quiz_date = COALESCE(NULLIF(quiz_date, ''), created_at)
                WHERE quiz_date IS NULL OR quiz_date = ''
            """)

        elif "date" in columns:
            conn.execute("""
                UPDATE quiz_history
                SET quiz_date = COALESCE(NULLIF(quiz_date, ''), date)
                WHERE quiz_date IS NULL OR quiz_date = ''
            """)

        conn.execute("""
            UPDATE quiz_history
            SET quiz_date = ?
            WHERE quiz_date IS NULL OR quiz_date = ''
        """, (date.today().isoformat(),))


def save_quiz_result(topic, score, total, difficulty):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            INSERT INTO quiz_history
            (quiz_date, topic, score, total, difficulty)
            VALUES (?, ?, ?, ?, ?)
        """, (
            date.today().isoformat(),
            topic,
            score,
            total,
            difficulty
        ))


def get_quiz_history():
    with sqlite3.connect(DB_NAME) as conn:
        return pd.read_sql_query(
            "SELECT * FROM quiz_history ORDER BY id DESC",
            conn
        )


initialize_database()


# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "quiz_data": None,
    "quiz_answers": {},
    "quiz_submitted": False,
    "quiz_saved": False,
    "quiz_topic": "",
    "quiz_difficulty": "Medium",
    "flashcards": [],
    "flashcard_index": 0,
    "show_flashcard_answer": False,
    "source_text": "",
    "source_topic": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# TEXT EXTRACTION
# =====================================================

def extract_text(uploaded_file):

    if uploaded_file is None:
        return ""

    filename = uploaded_file.name.lower()

    try:

        if filename.endswith(".pdf"):
            pdf = fitz.open(
                stream=uploaded_file.read(),
                filetype="pdf"
            )

            extracted = "\n".join(
                page.get_text() for page in pdf
            )

            pdf.close()
            return extracted.strip()

        if filename.endswith(".txt"):
            return uploaded_file.read().decode(
                "utf-8",
                errors="ignore"
            ).strip()

        return ""

    except Exception as e:
        st.error(f"Could not read the file: {e}")
        return ""


# =====================================================
# GEMINI API
# =====================================================

def call_gemini(prompt):

    if client is None:
        raise ValueError(
            "Gemini API key not found. Check your .env file."
        )

    last_error = None

    for attempt in range(3):

        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            if not response.text:
                raise ValueError(
                    "Gemini returned an empty response."
                )

            return response.text

        except Exception as e:
            last_error = e

            if attempt < 2:
                time.sleep(3 * (attempt + 1))

    raise RuntimeError(
        f"Gemini request failed: {last_error}"
    )


def parse_json_response(response):

    cleaned = response.strip()

    cleaned = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE
    )

    cleaned = re.sub(
        r"\s*```$",
        "",
        cleaned
    )

    try:
        return json.loads(cleaned)

    except json.JSONDecodeError:

        match = re.search(
            r"\{.*\}|\[.*\]",
            cleaned,
            re.DOTALL
        )

        if match:
            return json.loads(match.group(0))

        raise ValueError(
            "Could not understand Gemini's response."
        )


# =====================================================
# QUIZ GENERATION
# =====================================================

def generate_quiz(notes, number, difficulty):

    prompt = f"""
You are an expert educational quiz generator.

Create exactly {number} multiple-choice questions
using ONLY the study notes below.

Difficulty: {difficulty}

Return valid JSON in this format:

{{
  "topic": "Short topic name",
  "questions": [
    {{
      "question": "Question text",
      "options": [
        "Option A",
        "Option B",
        "Option C",
        "Option D"
      ],
      "answer": "Exact correct option text",
      "explanation": "Short explanation",
      "subtopic": "Relevant subtopic"
    }}
  ]
}}

Rules:
1. Exactly {number} questions.
2. Exactly four options per question.
3. Only one correct option.
4. Answer must match one option exactly.
5. Avoid duplicate questions.
6. Return JSON only.

STUDY NOTES:
{notes[:18000]}
"""

    data = parse_json_response(call_gemini(prompt))

    if not isinstance(data, dict):
        raise ValueError("Invalid quiz response.")

    valid_questions = []

    for q in data.get("questions", []):

        if not isinstance(q, dict):
            continue

        options = q.get("options", [])
        answer = q.get("answer", "")

        if (
            q.get("question")
            and isinstance(options, list)
            and len(options) == 4
            and answer in options
        ):
            valid_questions.append(q)

    if not valid_questions:
        raise ValueError(
            "No valid MCQs were generated."
        )

    if len(valid_questions) < number:
        raise ValueError(
            f"Gemini generated only {len(valid_questions)} valid "
            f"questions instead of {number}. Please try again."
        )

    data["questions"] = valid_questions[:number]

    return data


# =====================================================
# FLASHCARD GENERATION
# =====================================================

def generate_flashcards(notes):

    prompt = f"""
Create 10 useful study flashcards from these notes.

Return JSON only:

{{
  "flashcards": [
    {{
      "question": "Question or concept",
      "answer": "Clear and concise answer"
    }}
  ]
}}

STUDY NOTES:
{notes[:18000]}
"""

    data = parse_json_response(call_gemini(prompt))

    cards = data.get("flashcards", [])

    if not cards:
        raise ValueError(
            "No flashcards were generated."
        )

    return cards


# =====================================================
# HTML RENDERING
# =====================================================

def render_html(content):

    cleaned = str(content).strip()

    if hasattr(st, "html"):
        st.html(cleaned)
    else:
        st.markdown(
            cleaned,
            unsafe_allow_html=True
        )


# =====================================================
# UI HELPERS
# =====================================================

def show_hero(title, description, kicker):

    render_html(f"""
    <div class="hero">
        <div class="eyebrow">
            {html.escape(kicker)}
        </div>
        <h1>{html.escape(title)}</h1>
        <p>{html.escape(description)}</p>
    </div>
    """)


def section(kicker, title, description=None):

    render_html(f"""
    <div class="kicker">{html.escape(kicker)}</div>
    <div class="section-title">{html.escape(title)}</div>
    """)

    if description:
        st.caption(description)


# =====================================================
# TOP BRAND
# =====================================================

brand_left, brand_space, brand_right = st.columns([2, 5, 2])

with brand_left:

    render_html("""
    <div class="top-brand">
        <div class="brand-icon">L</div>
        <div>
            <div class="brand-name">LearnMate AI</div>
            <div class="brand-tagline">
                LEARN SMARTER. GO FURTHER.
            </div>
        </div>
    </div>
    """)

with brand_right:

    render_html("""
    <div style="
        text-align:right;
        color:#8f998f;
        font-size:11px;
        padding-top:13px;
    ">
        AI-POWERED LEARNING
    </div>
    """)


# =====================================================
# NAVIGATION - FIXED
# =====================================================

navigation_options = {
    "⌂  Home": "Home",
    "▤  Study Workspace": "Study Workspace",
    "▣  Flashcards": "Flashcards",
    "◷  Progress & Revision": "Progress & Revision",
    "ⓘ  About": "About"
}

selected_page = st.radio(
    "Main navigation",
    options=list(navigation_options.keys()),
    horizontal=True,
    label_visibility="collapsed",
    key="top_navigation"
)

# Direct mapping prevents page-name matching errors.
page = navigation_options[selected_page]


# =====================================================
# STUDY MATERIAL STATUS
# =====================================================

if st.session_state.source_text:

    st.caption(
        f"● Study material loaded: "
        f"{st.session_state.source_topic}"
    )

else:

    st.caption(
        "○ No study material loaded yet"
    )


# =====================================================
# HOME PAGE
# =====================================================

if page == "Home":
    st.error("TEST: NEW LEARNMATE HOME PAGE")

    show_hero(
        "Turn your notes into smarter learning.",
        "Upload your study material, generate AI-powered quizzes, "
        "revise with flashcards, and track your progress — "
        "all in one place.",
        "WELCOME TO LEARNMATE AI"
    )
    
    section(
        "ADD YOUR NOTES",
        "Upload a file or paste text",
        "Upload PDF/TXT notes or paste your study material."
    )

    uploaded_file = st.file_uploader(
        "Choose a PDF or TXT file",
        type=["pdf", "txt"],
        key="home_file_uploader"
    )

    home_topic = st.text_input(
        "Subject or topic",
        placeholder="e.g. Data Structures",
        key="home_topic"
    )

    home_notes = st.text_area(
        "Or paste your notes here",
        height=180,
        placeholder="Paste your study notes here...",
        key="home_notes"
    )

    if st.button("Load Study Material", key="home_load_material"):
        extracted = ""

        if uploaded_file is not None:
            extracted = extract_text(uploaded_file)

        if home_notes.strip():
            extracted = (
                extracted + "\n\n" + home_notes.strip()
            ).strip()

        if not extracted:
            st.warning("Please upload a file or paste your notes.")
        else:
            st.session_state.source_text = extracted
            st.session_state.source_topic = (
                home_topic.strip() or "General Study"
            )
            st.session_state.quiz_data = None
            st.session_state.quiz_answers = {}
            st.session_state.quiz_submitted = False
            st.session_state.quiz_saved = False

            st.success("Study material loaded successfully!")
            st.rerun()

    section(
        "YOUR LEARNING TOOLKIT",
        "Everything you need to learn better",
        "A focused workspace designed to make studying simpler."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        render_html("""
        <div class="dark-card">
            <div class="lime-text">01 / AI QUIZZES</div>
            <h3>Test your knowledge</h3>
            <p>
                Turn your notes into multiple-choice questions
                with answers and explanations.
            </p>
        </div>
        """)

    with c2:
        render_html("""
        <div class="dark-card">
            <div class="lime-text">02 / FLASHCARDS</div>
            <h3>Revise key concepts</h3>
            <p>
                Practise important terms and concepts
                using quick study cards.
            </p>
        </div>
        """)

    with c3:
        render_html("""
        <div class="dark-card">
            <div class="lime-text">03 / PROGRESS</div>
            <h3>Track your growth</h3>
            <p>
                Review your quiz scores and plan
                your next revision sessions.
            </p>
        </div>
        """)

    st.write("")

    section("GET STARTED", "Your study space")

    if st.session_state.source_text:
        st.success("Your study material is ready.")
    else:
        render_html("""
        <div class="dark-card">
            <h3>Ready to begin?</h3>
            <p>
                Open Study Workspace to upload a PDF or TXT file,
                or paste your notes.
            </p>
        </div>
        """)

    history = get_quiz_history()

    total_quizzes = len(history)
    average = 0

    if total_quizzes:

        scores = (
            history["score"] /
            history["total"].replace(0, pd.NA) * 100
        ).dropna()

        average = (
            round(scores.mean(), 1)
            if len(scores)
            else 0
        )

    m1, m2, m3 = st.columns(3)

    m1.metric("Quizzes completed", total_quizzes)
    m2.metric("Average score", f"{average}%")
    m3.metric("AI model", MODEL_NAME)

    render_html("""
    <div class="footer">
        LEARNMATE AI · LEARN SMARTER, NOT HARDER
    </div>
    """)


# =====================================================
# STUDY WORKSPACE
# =====================================================

elif page == "Study Workspace":

    show_hero(
        "Your personal study workspace.",
        "Bring your notes. Let AI help you practise, "
        "understand, and remember what matters.",
        "STUDY WORKSPACE"
    )

    section(
        "STEP 01",
        "Add your study material",
        "Upload PDF/TXT notes or paste your study material."
    )

    col1, col2 = st.columns(2)

    with col1:
        uploaded_file = st.file_uploader(
            "Upload PDF or TXT",
            type=["pdf", "txt"],
            key="study_file_uploader"
        )

    with col2:
        topic = st.text_input(
            "Subject or topic",
            value=st.session_state.source_topic,
            placeholder="e.g. Data Structures",
            key="study_topic_input"
        )

    pasted_notes = st.text_area(
        "Or paste your notes here",
        height=180,
        placeholder="Paste your study notes here...",
        key="study_notes_input"
    )

    if st.button(
        "Load Study Material",
        use_container_width=True,
        key="load_study_material"
    ):

        extracted = ""

        if uploaded_file is not None:
            extracted = extract_text(uploaded_file)

        if pasted_notes.strip():
            extracted = pasted_notes.strip()

        if not extracted:

            st.warning(
                "Please upload a PDF/TXT file or paste your notes first."
            )

        else:

            st.session_state.source_text = extracted

            st.session_state.source_topic = (
                topic.strip() or "General Study"
            )

            st.session_state.quiz_data = None
            st.session_state.quiz_answers = {}
            st.session_state.quiz_submitted = False
            st.session_state.quiz_saved = False

            st.success(
                "Study material loaded successfully!"
            )

            st.rerun()

    # SHOW LOADED MATERIAL

    if st.session_state.source_text:

        st.markdown("---")

        render_html(f"""
        <div class="dark-card">
            <div class="lime-text">MATERIAL READY</div>
            <h3>{html.escape(st.session_state.source_topic)}</h3>
            <p>
                {len(st.session_state.source_text):,}
                characters loaded.
            </p>
        </div>
        """)

        with st.expander("Preview study material"):
            st.text(
                st.session_state.source_text[:4000]
            )

        if st.button(
            "Remove Loaded Study Material",
            key="remove_study_material"
        ):

            st.session_state.source_text = ""
            st.session_state.source_topic = ""
            st.session_state.quiz_data = None
            st.session_state.quiz_answers = {}
            st.session_state.quiz_submitted = False
            st.session_state.quiz_saved = False

            st.rerun()

        st.markdown("---")

        section(
            "STEP 02",
            "Build your AI quiz",
            "Choose the number of questions and difficulty."
        )

        col1, col2 = st.columns(2)

        with col1:
            question_count = st.selectbox(
                "Number of questions",
                [5, 10, 15, 20]
            )

        with col2:
            difficulty = st.selectbox(
                "Difficulty",
                ["Easy", "Medium", "Hard"],
                index=1
            )

        if st.button(
            "Generate AI Quiz",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "LearnMate AI is creating your quiz..."
                ):

                    quiz = generate_quiz(
                        st.session_state.source_text,
                        question_count,
                        difficulty
                    )

                st.session_state.quiz_data = quiz
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.session_state.quiz_saved = False

                st.session_state.quiz_topic = (
                    st.session_state.source_topic
                    or quiz.get("topic", "General Study")
                )

                st.session_state.quiz_difficulty = difficulty

                st.success("Your quiz is ready!")

                st.rerun()

            except Exception as e:

                st.error(
                    f"Quiz generation failed: {e}"
                )

    else:

        st.info(
            "Upload your study material or paste your notes above. "
            "The quiz generator will appear after you load your material."
        )

    # =================================================
    # QUIZ DISPLAY
    # =================================================

    if st.session_state.quiz_data:

        st.markdown("---")

        section(
            "STEP 03",
            "Knowledge check",
            "Choose one answer for each question."
        )

        questions = st.session_state.quiz_data["questions"]

        if not st.session_state.quiz_submitted:

            with st.form("quiz_form"):

                selected_answers = {}

                for i, q in enumerate(questions):

                    question_text = html.escape(
                        str(q["question"])
                    )

                    render_html(f"""
                    <div class="quiz-question">
                        {i + 1:02d} &nbsp; {question_text}
                    </div>
                    """)

                    selected_answers[i] = st.radio(
                        f"Answer {i + 1}",
                        q["options"],
                        index=None,
                        key=f"quiz_option_{i}",
                        label_visibility="collapsed"
                    )

                submitted = st.form_submit_button(
                    "Submit My Answers",
                    use_container_width=True
                )

                if submitted:

                    st.session_state.quiz_answers = selected_answers
                    st.session_state.quiz_submitted = True

                    st.rerun()

        else:

            score = sum(
                1
                for i, q in enumerate(questions)
                if st.session_state.quiz_answers.get(i)
                == q["answer"]
            )

            total = len(questions)

            percentage = (
                round(score / total * 100, 1)
                if total
                else 0
            )

            section(
                "YOUR RESULT",
                "Quiz performance"
            )

            a, b, c = st.columns(3)

            a.metric("Correct answers", f"{score}/{total}")
            b.metric("Your score", f"{percentage}%")

            c.metric(
                "Performance",
                "Excellent"
                if percentage >= 80
                else "Good"
                if percentage >= 60
                else "Keep practising"
            )

            st.progress(percentage / 100)

            if percentage >= 80:
                st.success("Excellent work!")

            elif percentage >= 60:
                st.info("Good effort. Review the explanations.")

            else:
                st.warning(
                    "Keep practising to improve your score."
                )

            section("ANSWER KEY", "Review your answers")

            for i, q in enumerate(questions):

                user_answer = (
                    st.session_state.quiz_answers.get(i)
                )

                correct_answer = q["answer"]

                with st.expander(
                    f"Question {i + 1}: {q['question']}"
                ):

                    if user_answer == correct_answer:

                        st.success(
                            f"Your answer: {user_answer}"
                        )

                    else:

                        st.error(
                            f"Your answer: "
                            f"{user_answer or 'Not answered'}"
                        )

                        st.info(
                            f"Correct answer: {correct_answer}"
                        )

                    st.write(
                        "**Explanation:**",
                        q.get(
                            "explanation",
                            "No explanation available."
                        )
                    )

                    st.caption(
                        f"Subtopic: {q.get('subtopic', 'General')}"
                    )

            if not st.session_state.quiz_saved:

                if st.button("Save Result to My Progress"):

                    save_quiz_result(
                        st.session_state.quiz_topic,
                        score,
                        total,
                        st.session_state.quiz_difficulty
                    )

                    st.session_state.quiz_saved = True

                    st.success(
                        "Your result has been saved."
                    )

                    st.rerun()

            else:

                st.success(
                    "Your result has already been saved."
                )

            if st.button("Start a New Quiz"):

                st.session_state.quiz_data = None
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.session_state.quiz_saved = False

                st.rerun()


# =====================================================
# FLASHCARDS
# =====================================================

elif page == "Flashcards":

    show_hero(
        "Make every revision count.",
        "Turn important ideas from your notes into quick study cards.",
        "FLASHCARD STUDIO"
    )

    if not st.session_state.source_text:

        st.info(
            "Load study material in Study Workspace "
            "before generating flashcards."
        )

    else:

        if st.button(
            "Generate Flashcards",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Creating your flashcards..."
                ):

                    cards = generate_flashcards(
                        st.session_state.source_text
                    )

                st.session_state.flashcards = cards
                st.session_state.flashcard_index = 0
                st.session_state.show_flashcard_answer = False

                st.success(
                    f"{len(cards)} flashcards created."
                )

                st.rerun()

            except Exception as e:

                st.error(
                    f"Flashcard generation failed: {e}"
                )

    cards = st.session_state.flashcards

    if cards:

        total = len(cards)

        index = max(
            0,
            min(
                st.session_state.flashcard_index,
                total - 1
            )
        )

        st.session_state.flashcard_index = index

        st.markdown("---")

        st.caption(
            f"CARD {index + 1:02d} / {total:02d}"
        )

        st.progress((index + 1) / total)

        current = cards[index]

        question = html.escape(
            str(current.get("question", ""))
        )

        answer = html.escape(
            str(current.get("answer", ""))
        )

        render_html(f"""
        <div class="flashcard">
            <div class="fc-label">QUESTION</div>
            <h2>{question}</h2>
        </div>
        """)

        st.write("")

        button_label = (
            "Hide Answer"
            if st.session_state.show_flashcard_answer
            else "Reveal Answer"
        )

        if st.button(
            button_label,
            use_container_width=True
        ):

            st.session_state.show_flashcard_answer = (
                not st.session_state.show_flashcard_answer
            )

            st.rerun()

        if st.session_state.show_flashcard_answer:

            render_html(f"""
            <div class="flashcard">
                <div class="fc-label">ANSWER</div>
                <h2>{answer}</h2>
            </div>
            """)

        st.write("")

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "← Previous",
                use_container_width=True
            ):

                st.session_state.flashcard_index = max(
                    0,
                    index - 1
                )

                st.session_state.show_flashcard_answer = False

                st.rerun()

        with col2:

            if st.button(
                "Next →",
                use_container_width=True
            ):

                st.session_state.flashcard_index = min(
                    total - 1,
                    index + 1
                )

                st.session_state.show_flashcard_answer = False

                st.rerun()


# =====================================================
# PROGRESS & REVISION
# =====================================================

elif page == "Progress & Revision":

    show_hero(
        "See how far you have come.",
        "Understand your performance, celebrate progress, "
        "and plan what to revise next.",
        "YOUR LEARNING ANALYTICS"
    )

    history = get_quiz_history()

    if history.empty:

        st.info(
            "Your dashboard will appear after you "
            "complete and save a quiz."
        )

    else:

        history["percentage"] = (
            history["score"] /
            history["total"].replace(0, pd.NA) * 100
        ).fillna(0).round(1)

        total_quizzes = len(history)
        average_score = round(
            history["percentage"].mean(), 1
        )
        best_score = round(
            history["percentage"].max(), 1
        )

        m1, m2, m3 = st.columns(3)

        m1.metric("Quizzes completed", total_quizzes)
        m2.metric("Average score", f"{average_score}%")
        m3.metric("Best score", f"{best_score}%")

        st.markdown("---")

        section(
            "PERFORMANCE",
            "Your score trend"
        )

        history["quiz_date"] = pd.to_datetime(
            history["quiz_date"],
            errors="coerce"
        )

        chart_data = history.dropna(
            subset=["quiz_date"]
        ).sort_values("quiz_date")

        if not chart_data.empty:

            fig = px.line(
                chart_data,
                x="quiz_date",
                y="percentage",
                markers=True,
                labels={
                    "quiz_date": "Date",
                    "percentage": "Score (%)"
                }
            )

            fig.update_traces(
                line=dict(
                    color="#c6f34a",
                    width=3
                ),
                marker=dict(
                    size=9,
                    color="#c6f34a"
                )
            )

            fig.update_layout(
                paper_bgcolor="#101211",
                plot_bgcolor="#101211",
                font=dict(color="#f5f7f2"),
                xaxis=dict(gridcolor="#293029"),
                yaxis=dict(
                    gridcolor="#293029",
                    range=[0, 100]
                ),
                margin=dict(
                    l=15,
                    r=15,
                    t=25,
                    b=15
                )
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        section(
            "HISTORY",
            "Recent quiz attempts"
        )

        display = history[
            [
                "quiz_date",
                "topic",
                "score",
                "total",
                "difficulty",
                "percentage"
            ]
        ].copy()

        display.columns = [
            "Date",
            "Topic",
            "Score",
            "Questions",
            "Difficulty",
            "Percentage"
        ]

        st.dataframe(
            display,
            use_container_width=True,
            hide_index=True
        )

    st.markdown("---")

    section(
        "PLAN AHEAD",
        "Revision planner",
        "Create a spaced-revision schedule for any topic."
    )

    revision_topic = st.text_input(
        "Topic to revise",
        placeholder="e.g. Operating Systems"
    )

    start_date = st.date_input(
        "Start date",
        value=date.today()
    )

    if st.button(
        "Create Revision Schedule",
        use_container_width=True
    ):

        if not revision_topic.strip():

            st.warning("Enter a topic first.")

        else:

            intervals = [1, 3, 7, 14, 30]

            schedule = pd.DataFrame([
                {
                    "Topic": revision_topic.strip(),
                    "Revision": f"Revision {i + 1}",
                    "When": f"After {days} days",
                    "Date": (
                        start_date + timedelta(days=days)
                    ).isoformat()
                }
                for i, days in enumerate(intervals)
            ])

            st.success(
                "Your revision schedule is ready."
            )

            st.dataframe(
                schedule,
                use_container_width=True,
                hide_index=True
            )


# =====================================================
# ABOUT
# =====================================================

elif page == "About":

    show_hero(
        "A smarter way to study.",
        "LearnMate AI transforms your existing study material "
        "into interactive learning experiences.",
        "ABOUT THE PROJECT"
    )

    section(
        "THE IDEA",
        "What is LearnMate AI?"
    )

    render_html("""
    <div class="dark-card">
        <p>
            LearnMate AI is an AI-powered educational assistant
            that helps students practise and revise using their
            own study notes.

            Upload learning material and generate quizzes,
            flashcards, explanations, and revision plans
            from one workspace.
        </p>
    </div>
    """)

    st.write("")

    section(
        "WHAT'S INCLUDED",
        "Built for focused learning"
    )

    c1, c2 = st.columns(2)

    with c1:

        render_html("""
        <div class="dark-card">
            <h3>AI quiz generator</h3>
            <p>
                Create MCQs from uploaded notes,
                with difficulty options and explanations.
            </p>
            <br>
            <h3>Flashcard studio</h3>
            <p>
                Generate quick question-and-answer
                cards for revision.
            </p>
        </div>
        """)

    with c2:

        render_html("""
        <div class="dark-card">
            <h3>Progress dashboard</h3>
            <p>
                Save quiz results and review score trends.
            </p>
            <br>
            <h3>Revision planner</h3>
            <p>
                Create a spaced-revision schedule
                for your study topics.
            </p>
        </div>
        """)

    st.write("")

    section(
        "TECHNOLOGY",
        "Powered by"
    )

    a, b, c = st.columns(3)

    with a:
        render_html("""
        <div class="dark-card">
            <h3>Python</h3>
            <p>Application logic</p>
        </div>
        """)

    with b:
        render_html("""
        <div class="dark-card">
            <h3>Streamlit</h3>
            <p>Interactive interface</p>
        </div>
        """)

    with c:
        render_html("""
        <div class="dark-card">
            <h3>Google Gemini</h3>
            <p>AI generation</p>
        </div>
        """)

    render_html("""
    <div class="footer">
        LEARNMATE AI · LEARN SMARTER, NOT HARDER
    </div>
    """)
