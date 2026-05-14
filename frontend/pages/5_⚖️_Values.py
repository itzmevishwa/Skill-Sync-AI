"""Page 5 — Work values ranking."""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared import init_session_state, inject_css, page_header, render_progress, nav_buttons, render_theme_toggle

st.set_page_config(page_title="Values | Skill Sync AI", page_icon="⚖️", layout="wide")
init_session_state()
render_theme_toggle()
inject_css()

page_header(
    "⚖️ What do you value at work?",
    "Section 5 of 6 — Rank these 8 work values from most to least important",
)
render_progress(5)

st.info(
    "💡 Assign a rank from **1 (most important)** to **8 (least important)** to each value.  \n"
    "Every value must get a unique rank — no ties."
)

VALUE_DESCRIPTIONS = {
    "salary": "💰 **Salary** — high compensation and financial reward",
    "work_life_balance": "🌅 **Work-life balance** — predictable hours, time for personal life",
    "impact": "🌍 **Impact** — making a meaningful difference in the world or people's lives",
    "stability": "🏛 **Stability** — job security, predictable career path, low risk",
    "creativity": "🎨 **Creativity** — freedom to create, design, and innovate",
    "growth": "📈 **Growth** — fast learning, promotions, expanding responsibilities",
    "autonomy": "🧭 **Autonomy** — freedom in how you work, minimal micromanagement",
    "recognition": "🏆 **Recognition** — visibility, awards, public acknowledgment",
}

st.markdown("---")

# Render rank selectors
new_ranking = {}
cols = st.columns(2)
for i, (value_key, description) in enumerate(VALUE_DESCRIPTIONS.items()):
    with cols[i % 2]:
        st.markdown(description)
        rank = st.selectbox(
            f"Rank for {value_key}",
            options=[1, 2, 3, 4, 5, 6, 7, 8],
            index=st.session_state.values_ranking.get(value_key, i + 1) - 1,
            key=f"rank_{value_key}",
            label_visibility="collapsed",
        )
        new_ranking[value_key] = rank
        st.markdown("")

st.session_state.values_ranking = new_ranking

# Check for duplicate ranks
ranks_used = list(new_ranking.values())
has_duplicates = len(set(ranks_used)) != len(ranks_used)

st.markdown("---")
if has_duplicates:
    st.error("⚠️ Each value must have a unique rank from 1 to 8. Please fix the duplicates above.")
else:
    nav_buttons(prev_page="pages/4_💭_Interests.py", next_page="pages/6_🎯_Constraints.py")