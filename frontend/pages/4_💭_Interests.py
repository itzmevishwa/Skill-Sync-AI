"""Page 4 — Interests & industries."""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared import init_session_state, inject_css, page_header, render_progress, nav_buttons, render_theme_toggle

st.set_page_config(page_title="Interests | Skill Sync AI", page_icon="💭", layout="wide")
init_session_state()
render_theme_toggle()
inject_css()

page_header("💭 What genuinely interests you?", "Section 4 of 6 — Beyond skills, what excites you?")
render_progress(4)

INTEREST_TAGS = [
    "Artificial Intelligence", "Machine Learning", "Web Development", "Mobile Apps",
    "Cybersecurity", "Cloud Computing", "Blockchain", "Game Development", "AR/VR",
    "Data Analytics", "Quantitative Finance", "Stock Markets", "Startups",
    "Product Management", "UX Design", "Graphic Design", "Content Creation",
    "Filmmaking", "Photography", "Writing", "Journalism", "Public Speaking",
    "Teaching", "Mentoring", "Social Impact", "Sustainability", "Healthcare",
    "Mental Health", "Sports", "Gaming", "Music", "Travel", "Cooking",
    "Architecture", "Interior Design", "Fashion", "Politics", "Law",
    "Renewable Energy", "Space & Aerospace", "Robotics", "IoT", "EdTech", "FinTech",
]

st.session_state.interests = st.multiselect(
    "Pick everything that genuinely excites you (5-15 picks ideal):",
    INTEREST_TAGS,
    default=st.session_state.interests,
)

st.markdown("### 🏭 Industries you'd like to work in")
INDUSTRY_TAGS = [
    "Software / IT Services", "Tech Product (FAANG-style)", "Startups", "FinTech",
    "Banking & Finance", "Consulting", "Healthcare", "Pharma", "Education / EdTech",
    "Media & Entertainment", "Gaming", "E-commerce", "Manufacturing",
    "Automotive", "Aerospace", "Defense", "Energy", "Renewables",
    "Government / Public Sector", "Non-profit / Social Sector",
    "Research / Academia", "Real Estate", "Hospitality", "Agriculture / AgriTech",
]
st.session_state.industries_of_interest = st.multiselect(
    "Choose 2-5 industries:",
    INDUSTRY_TAGS,
    default=st.session_state.industries_of_interest,
)

st.markdown("---")

ready = len(st.session_state.interests) >= 3
if not ready:
    st.warning("Please pick at least 3 interests to continue.")

if ready:
    nav_buttons(prev_page="pages/3_🛠_Skills.py", next_page="pages/5_⚖️_Values.py")