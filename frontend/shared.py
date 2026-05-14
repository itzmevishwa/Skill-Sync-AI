"""
Shared helpers for all Streamlit pages.
Centralizes session state, API calls, theming, and styling.
"""
import streamlit as st
import requests

API_BASE = "http://127.0.0.1:8001"


# ============================================================
# SESSION STATE — persists data across all quiz pages
# ============================================================

def init_session_state():
    """Initialize all session state keys with defaults."""
    defaults = {
        # Profile
        "name": "",
        "age": 20,
        "email": "",
        "education_stage": "",
        "field_of_study": "",
        "cgpa_or_percentage": "",
        "graduation_year": 2026,
        "languages_known": [],

        # RIASEC
        "riasec_answers": {},
        "riasec_result": None,

        # Skills
        "technical_skills": [],
        "soft_skills": [],
        "tools_known": [],

        # Interests
        "interests": [],
        "industries_of_interest": [],

        # Values
        "values_ranking": {
            "salary": 1, "work_life_balance": 2, "impact": 3, "stability": 4,
            "creativity": 5, "growth": 6, "autonomy": 7, "recognition": 8,
        },

        # Constraints
        "preferred_work_mode": "",
        "location_preference": "",
        "monthly_learning_hours": 10,
        "budget_for_courses_inr": 0,

        # AI response
        "ai_response": None,

        # 🆕 Theme preference (default = light)
        "theme_mode": "Light",
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# ============================================================
# PROGRESS TRACKING
# ============================================================

STEPS = [
    "👤 Profile",
    "🧠 RIASEC",
    "🛠 Skills",
    "💭 Interests",
    "⚖️ Values",
    "🎯 Constraints",
    "📊 Results",
]


def render_progress(current_step: int):
    progress = current_step / len(STEPS)
    st.progress(progress, text=f"Step {current_step} of {len(STEPS)}: {STEPS[current_step - 1]}")


# ============================================================
# API HELPERS
# ============================================================

def api_get(endpoint: str):
    try:
        response = requests.get(f"{API_BASE}{endpoint}", timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        st.error("⚠️ Cannot reach backend. Start it with: `uvicorn backend.main:app --reload`")
        st.stop()
    except Exception as e:
        st.error(f"Error: {e}")
        st.stop()


def api_post(endpoint: str, payload: dict):
    try:
        response = requests.post(f"{API_BASE}{endpoint}", json=payload, timeout=120)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        st.error("⚠️ Cannot reach backend. Start it with: `uvicorn backend.main:app --reload`")
        st.stop()
    except requests.exceptions.HTTPError as e:
        st.error(f"Backend error: {e.response.status_code} — {e.response.text}")
        st.stop()
    except Exception as e:
        st.error(f"Error: {e}")
        st.stop()


# ============================================================
# COMMON UI ELEMENTS
# ============================================================

def page_header(title: str, subtitle: str = ""):
    st.markdown(f"## {title}")
    if subtitle:
        st.caption(subtitle)
    st.markdown("---")


def nav_buttons(prev_page: str = None, next_page: str = None, next_label: str = "Next →"):
    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        if prev_page:
            if st.button("← Previous", use_container_width=True):
                st.switch_page(prev_page)
    with col3:
        if next_page:
            if st.button(next_label, type="primary", use_container_width=True):
                st.switch_page(next_page)


# ============================================================
# THEME TOGGLE — sidebar control
# ============================================================

def render_theme_toggle():
    """Sidebar theme switcher. Call once per page, near the top of the page logic."""
    with st.sidebar:
        st.markdown("### 🎨 Theme")
        st.session_state.theme_mode = st.radio(
            "Choose theme",
            options=["Light", "Dark"],
            index=0 if st.session_state.theme_mode == "Light" else 1,
            horizontal=True,
            label_visibility="collapsed",
            key="theme_radio",
        )
        st.markdown("---")


# ============================================================
# CSS — LIGHT MODE
# ============================================================

LIGHT_CSS = """
<style>
.stApp { background: #FFFFFF !important; }
.main, .main .block-container { background: #FFFFFF !important; color: #0F172A !important; }

/* Typography */
.main h1, .main h2, .main h3, .main h4 { color: #0F172A !important; }
.main h1 { font-weight: 800 !important; letter-spacing: -0.5px; }
.main h2 { font-weight: 700 !important; margin-top: 1.5rem; }
.main h3 { font-weight: 600 !important; color: #334155 !important; }
.main p, .main li, .main label { color: #334155 !important; }

/* Buttons */
.stButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.55rem 1.2rem !important;
    transition: all 0.2s ease !important;
    background: #FFFFFF !important;
    color: #1E293B !important;
    border: 1px solid #E2E8F0 !important;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 14px rgba(79, 70, 229, 0.2) !important;
    border-color: #4F46E5 !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%) !important;
    color: white !important;
    border: none !important;
    box-shadow: 0 4px 14px rgba(79, 70, 229, 0.3) !important;
}
.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #4338CA 0%, #6D28D9 100%) !important;
    box-shadow: 0 6px 20px rgba(79, 70, 229, 0.45) !important;
}

/* Metrics */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, #F8FAFC 0%, #F1F5F9 100%);
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 1rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
}
[data-testid="stMetricValue"] { font-weight: 800 !important; color: #4F46E5 !important; }
[data-testid="stMetricLabel"] { color: #64748B !important; font-weight: 600 !important; }

/* Progress bars */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #4F46E5 0%, #7C3AED 100%) !important;
}

/* Expanders */
[data-testid="stExpander"] summary {
    background: #F8FAFC !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    border: 1px solid #E2E8F0 !important;
    color: #0F172A !important;
}
[data-testid="stExpander"] summary:hover {
    background: #F1F5F9 !important;
    border-color: #4F46E5 !important;
}

/* Tabs */
.stTabs [data-baseweb="tab"] {
    border-radius: 10px 10px 0 0;
    padding: 10px 18px;
    background: #F1F5F9 !important;
    color: #475569 !important;
    font-weight: 600 !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%) !important;
    color: white !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%) !important;
    border-right: 1px solid #E2E8F0;
}
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color: #4F46E5 !important; }
[data-testid="stSidebar"] * { color: #0F172A; }

/* Dividers */
hr {
    margin: 1.5rem 0 !important;
    border: none !important;
    height: 1px !important;
    background: linear-gradient(90deg, transparent, #E2E8F0, transparent) !important;
}

/* Inputs */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stNumberInput > div > div > input {
    border-radius: 8px !important;
    border: 1px solid #E2E8F0 !important;
    background: #FFFFFF !important;
    color: #0F172A !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus,
.stNumberInput > div > div > input:focus {
    border-color: #4F46E5 !important;
    box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.15) !important;
}

/* Multiselect chips */
[data-baseweb="tag"] {
    background: linear-gradient(135deg, #EEF2FF 0%, #F3E8FF 100%) !important;
    color: #4F46E5 !important;
    border: 1px solid #C7D2FE !important;
    font-weight: 600 !important;
    border-radius: 8px !important;
}

/* Career match card */
.match-card {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
    color: white;
    padding: 1.5rem;
    border-radius: 16px;
    box-shadow: 0 10px 30px rgba(79, 70, 229, 0.25);
    margin: 1rem 0;
}
.match-card h2 { color: white !important; margin: 0 !important; font-weight: 800 !important; }
.match-card .match-score { font-size: 3rem; font-weight: 800; line-height: 1; color: white !important; }
.match-card div { color: white !important; }

#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }
</style>
"""


DARK_CSS = """
<style>
/* ==========================================================
   GLOBAL BACKGROUNDS — force dark everywhere
   ========================================================== */
html, body, .stApp, [data-testid="stAppViewContainer"], 
[data-testid="stHeader"], [data-testid="stToolbar"] {
    background: #0F172A !important;
    color: #F1F5F9 !important;
}
.main, .main .block-container, [data-testid="stMain"] {
    background: #0F172A !important;
    color: #F1F5F9 !important;
}

/* ==========================================================
   UNIVERSAL TEXT — nuclear option, force light text on EVERYTHING
   ========================================================== */
.stApp, .stApp * {
    color: #E2E8F0 !important;
}

/* Override the "*" rule for elements that should NOT be forced */
.stApp .match-card,
.stApp .match-card *,
.stApp .stButton > button[kind="primary"],
.stApp .stButton > button[kind="primary"] *,
.stApp .stTabs [aria-selected="true"],
.stApp .stTabs [aria-selected="true"] *,
.stApp [data-testid="stMetricValue"] {
    color: white !important;
}

/* Metric value should stay violet */
.stApp [data-testid="stMetricValue"] {
    color: #A78BFA !important;
}

/* Headings get brighter white */
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {
    color: #F8FAFC !important;
}

/* Links get violet */
.stApp a {
    color: #A78BFA !important;
}

/* Markdown bold text */
.stApp strong, .stApp b {
    color: #FFFFFF !important;
}

/* Code blocks */
.stApp code {
    background: #1E293B !important;
    color: #C7D2FE !important;
    padding: 2px 6px;
    border-radius: 4px;
}

/* ==========================================================
   MARKDOWN BLOCKS
   ========================================================== */
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] * {
    color: #E2E8F0 !important;
}
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {
    color: #F8FAFC !important;
}

/* ==========================================================
   BUTTONS
   ========================================================== */
.stButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.55rem 1.2rem !important;
    transition: all 0.2s ease !important;
    background: #1E293B !important;
    color: #F1F5F9 !important;
    border: 1px solid #334155 !important;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 18px rgba(124, 58, 237, 0.45) !important;
    border-color: #7C3AED !important;
    background: #334155 !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%) !important;
    color: white !important;
    border: none !important;
    box-shadow: 0 4px 18px rgba(124, 58, 237, 0.5) !important;
}
.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #6D28D9 0%, #4338CA 100%) !important;
    box-shadow: 0 6px 24px rgba(124, 58, 237, 0.7) !important;
}

/* Download buttons */
.stDownloadButton > button {
    background: #1E293B !important;
    color: #F1F5F9 !important;
    border: 1px solid #334155 !important;
}

/* ==========================================================
   METRICS
   ========================================================== */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, #1E293B 0%, #334155 100%) !important;
    border: 1px solid #475569 !important;
    border-radius: 12px;
    padding: 1rem;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
}
[data-testid="stMetricValue"] {
    font-weight: 800 !important;
    color: #A78BFA !important;
}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * {
    color: #94A3B8 !important;
    font-weight: 600 !important;
}

/* ==========================================================
   PROGRESS BARS
   ========================================================== */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #4F46E5 0%, #7C3AED 100%) !important;
}

/* ==========================================================
   EXPANDERS
   ========================================================== */
[data-testid="stExpander"] {
    background: transparent !important;
}
[data-testid="stExpander"] summary {
    background: #1E293B !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    border: 1px solid #334155 !important;
    color: #F1F5F9 !important;
}
[data-testid="stExpander"] summary:hover {
    background: #334155 !important;
    border-color: #7C3AED !important;
}
[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
    background: #1E293B !important;
    border: 1px solid #334155 !important;
    border-top: none !important;
    border-radius: 0 0 8px 8px !important;
}

/* ==========================================================
   TABS
   ========================================================== */
.stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 1px solid #334155 !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px 10px 0 0;
    padding: 10px 18px;
    background: #1E293B !important;
    color: #94A3B8 !important;
    font-weight: 600 !important;
}
.stTabs [data-baseweb="tab"] * {
    color: #94A3B8 !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%) !important;
    color: white !important;
}
.stTabs [aria-selected="true"] * {
    color: white !important;
}

/* ==========================================================
   ALERT BOXES (info, success, warning, error)
   ========================================================== */
.stAlert, [data-testid="stAlert"] {
    border-radius: 12px !important;
    background: #1E293B !important;
    border-left-width: 4px !important;
}
.stAlert *, [data-testid="stAlert"] * {
    color: #F1F5F9 !important;
}

/* ==========================================================
   SIDEBAR
   ========================================================== */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%) !important;
    border-right: 1px solid #334155 !important;
}
[data-testid="stSidebar"] * {
    color: #E2E8F0 !important;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #A78BFA !important;
}
[data-testid="stSidebar"] a {
    color: #C7D2FE !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] * {
    color: #E2E8F0 !important;
}

/* ==========================================================
   DIVIDERS
   ========================================================== */
hr {
    margin: 1.5rem 0 !important;
    border: none !important;
    height: 1px !important;
    background: linear-gradient(90deg, transparent, #475569, transparent) !important;
}

/* ==========================================================
   INPUT FIELDS
   ========================================================== */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stNumberInput > div > div > input,
.stDateInput > div > div > input {
    border-radius: 8px !important;
    border: 1px solid #334155 !important;
    background: #1E293B !important;
    color: #F1F5F9 !important;
}
.stTextInput > div > div > input::placeholder,
.stTextArea > div > div > textarea::placeholder {
    color: #64748B !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus,
.stNumberInput > div > div > input:focus {
    border-color: #7C3AED !important;
    box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.3) !important;
}

/* Labels for inputs */
.stTextInput label,
.stTextArea label,
.stNumberInput label,
.stSelectbox label,
.stMultiSelect label,
.stRadio label,
.stCheckbox label,
.stSlider label,
.stDateInput label {
    color: #F1F5F9 !important;
    font-weight: 600 !important;
}

/* Selectbox + dropdowns */
[data-baseweb="select"] > div {
    background: #1E293B !important;
    border-color: #334155 !important;
    color: #F1F5F9 !important;
}
[data-baseweb="select"] * {
    color: #F1F5F9 !important;
}
[data-baseweb="popover"],
[data-baseweb="menu"] {
    background: #1E293B !important;
}
[data-baseweb="menu"] li {
    color: #E2E8F0 !important;
}
[data-baseweb="menu"] li:hover {
    background: #334155 !important;
}

/* ==========================================================
   MULTISELECT CHIPS
   ========================================================== */
[data-baseweb="tag"] {
    background: linear-gradient(135deg, #312E81 0%, #4C1D95 100%) !important;
    color: #C7D2FE !important;
    border: 1px solid #6366F1 !important;
    font-weight: 600 !important;
    border-radius: 8px !important;
}
[data-baseweb="tag"] * {
    color: #C7D2FE !important;
}

/* ==========================================================
   SLIDERS
   ========================================================== */
.stSlider [data-baseweb="slider"] [role="slider"] {
    background: #7C3AED !important;
    border-color: #7C3AED !important;
}
.stSlider [data-testid="stTickBar"] * {
    color: #94A3B8 !important;
}

/* ==========================================================
   CHECKBOXES & RADIO
   ========================================================== */
.stCheckbox label *, .stRadio label * {
    color: #E2E8F0 !important;
}

/* ==========================================================
   CAPTIONS / SMALL TEXT
   ========================================================== */
.main small,
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] * {
    color: #94A3B8 !important;
}

/* ==========================================================
   CAREER MATCH CARD
   ========================================================== */
.match-card {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
    padding: 1.5rem;
    border-radius: 16px;
    box-shadow: 0 10px 30px rgba(124, 58, 237, 0.4);
    margin: 1rem 0;
}
.match-card,
.match-card * {
    color: white !important;
}
.match-card h2 {
    color: white !important;
    margin: 0 !important;
    font-weight: 800 !important;
}
.match-card .match-score {
    font-size: 3rem;
    font-weight: 800;
    line-height: 1;
    color: white !important;
}

/* ==========================================================
   PLOTLY CHARTS — dark background
   ========================================================== */
.js-plotly-plot, .plot-container {
    background: transparent !important;
}

/* ==========================================================
   HIDE STREAMLIT BRANDING
   ========================================================== */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }
</style>
"""


def inject_css():
    """
    Inject CSS based on current theme preference (Light/Dark).
    Read from st.session_state.theme_mode.
    """
    mode = st.session_state.get("theme_mode", "Light")
    css = DARK_CSS if mode == "Dark" else LIGHT_CSS
    st.markdown(css, unsafe_allow_html=True)