"""Page 3 — Skills inventory."""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared import init_session_state, inject_css, page_header, render_progress, nav_buttons, render_theme_toggle

st.set_page_config(page_title="Skills | Skill Sync AI", page_icon="🛠", layout="wide")
init_session_state()
render_theme_toggle()
inject_css()

page_header("🛠 Your Skills Inventory", "Section 3 of 6 — Tell us what you can already do")
render_progress(3)

# Show their RIASEC code as a checkpoint
if st.session_state.riasec_result:
    with st.expander("🎉 Your RIASEC profile (from the previous step)", expanded=False):
        st.markdown(f"**Holland Code:** `{st.session_state.riasec_result['holland_code']}`")
        st.caption(st.session_state.riasec_result["interpretation"])

st.markdown("### 💻 Technical Skills")
st.caption("Add the technical skills you have, and rate your honest current proficiency.")

# Predefined skill catalog (categorized for ease of selection)
SKILL_CATALOG = {
    "Programming": ["Python", "Java", "C++", "JavaScript", "TypeScript", "Go", "Rust", "C#", "Kotlin", "Swift", "R"],
    "Web/Mobile": ["React", "Angular", "Vue", "Next.js", "Node.js", "Django", "Flask", "FastAPI", "Spring Boot", "Flutter", "React Native"],
    "Data & AI": ["SQL", "Pandas", "NumPy", "TensorFlow", "PyTorch", "Scikit-learn", "Tableau", "Power BI", "Spark", "LangChain"],
    "Cloud & DevOps": ["AWS", "Azure", "GCP", "Docker", "Kubernetes", "Terraform", "Jenkins", "Git", "Linux"],
    "Design": ["Figma", "Adobe XD", "Photoshop", "Illustrator", "Premiere Pro", "After Effects", "Blender"],
    "Business": ["Excel (advanced)", "Financial Modeling", "Tally", "SAP", "Salesforce", "Google Analytics", "Notion"],
}

selected_technical = []
for category, skills in SKILL_CATALOG.items():
    with st.expander(f"📂 {category}", expanded=False):
        cols = st.columns(3)
        for i, skill in enumerate(skills):
            with cols[i % 3]:
                # Check if user already had this skill
                existing = next((s for s in st.session_state.technical_skills if s["name"] == skill), None)
                default_checked = existing is not None
                default_level = existing["proficiency"] if existing else "Beginner"

                if st.checkbox(skill, value=default_checked, key=f"skill_{skill}"):
                    level = st.select_slider(
                        f"{skill} level",
                        options=["Beginner", "Intermediate", "Advanced", "Expert"],
                        value=default_level,
                        key=f"level_{skill}",
                        label_visibility="collapsed",
                    )
                    selected_technical.append({"name": skill, "proficiency": level})

st.session_state.technical_skills = selected_technical

st.markdown("---")
st.markdown("### 🗣 Soft Skills")
st.session_state.soft_skills = st.multiselect(
    "Pick the soft skills you genuinely consider strong:",
    ["Communication", "Leadership", "Teamwork", "Problem solving", "Critical thinking",
     "Time management", "Adaptability", "Creativity", "Empathy", "Public speaking",
     "Negotiation", "Conflict resolution", "Decision making", "Emotional intelligence"],
    default=st.session_state.soft_skills,
)

st.markdown("### 🧰 Tools you know")
st.session_state.tools_known = st.multiselect(
    "Tools, platforms, or software you're comfortable using:",
    ["VS Code", "GitHub", "Jira", "Confluence", "Notion", "Slack", "MS Office",
     "Google Workspace", "Postman", "MongoDB", "PostgreSQL", "MySQL", "Redis",
     "Linux Terminal", "PowerShell", "Canva", "Trello"],
    default=st.session_state.tools_known,
)

st.markdown("---")
nav_buttons(prev_page="pages/2_🧠_RIASEC_Quiz.py", next_page="pages/4_💭_Interests.py")