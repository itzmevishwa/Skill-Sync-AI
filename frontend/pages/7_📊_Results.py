"""Page 7 — AI-generated career report dashboard."""
import streamlit as st
import sys
from pathlib import Path

# Path setup MUST come before importing from shared
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import requests
import pandas as pd
import plotly.graph_objects as go

from shared import init_session_state, inject_css, page_header, render_progress, api_post, API_BASE, nav_buttons, render_theme_toggle

st.set_page_config(page_title="Results | Skill Sync AI", page_icon="📊", layout="wide")
init_session_state()
render_theme_toggle()
inject_css()

page_header(f"📊 Career Report for {st.session_state.name or 'You'}", "")
render_progress(7)


def build_payload() -> dict:
    """Assemble the full AssessmentInput payload from session state."""
    return {
        "name": st.session_state.name,
        "age": st.session_state.age,
        "email": st.session_state.email or None,
        "education_stage": st.session_state.education_stage,
        "field_of_study": st.session_state.field_of_study,
        "cgpa_or_percentage": st.session_state.cgpa_or_percentage or None,
        "graduation_year": st.session_state.graduation_year,
        "languages_known": st.session_state.languages_known,
        "riasec_scores": st.session_state.riasec_result["scores"],
        "technical_skills": st.session_state.technical_skills,
        "soft_skills": st.session_state.soft_skills,
        "tools_known": st.session_state.tools_known,
        "interests": st.session_state.interests,
        "industries_of_interest": st.session_state.industries_of_interest,
        "work_values": st.session_state.values_ranking,
        "preferred_work_mode": st.session_state.preferred_work_mode,
        "location_preference": st.session_state.location_preference,
        "monthly_learning_hours": st.session_state.monthly_learning_hours,
        "budget_for_courses_inr": st.session_state.budget_for_courses_inr,
    }


# ============================================================
# GENERATE THE REPORT (only once)
# ============================================================

if st.session_state.ai_response is None:
    if not st.session_state.riasec_result:
        st.error("⚠️ Please complete the RIASEC quiz first.")
        if st.button("Go to RIASEC Quiz"):
            st.switch_page("pages/2_🧠_RIASEC_Quiz.py")
        st.stop()

    with st.spinner("🤖 Gemini is generating your personalized career report... (this takes 15-30 seconds)"):
        payload = build_payload()
        response = api_post("/assessment/generate", payload)
        st.session_state.ai_response = response

ai = st.session_state.ai_response

# ============================================================
# HERO HEADER — Holland Code badge + report meta
# ============================================================

st.markdown(
    f"""
    <div style="
        background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
        border-radius: 16px;
        padding: 32px 36px;
        margin-bottom: 24px;
        color: white;
        position: relative;
        overflow: hidden;
    ">
        <div style="font-size: 0.8rem; font-weight: 600; letter-spacing: 0.1em; opacity: 0.85;">
            PERSONALIZED CAREER REPORT
        </div>
        <div style="font-size: 2.2rem; font-weight: 800; margin-top: 6px; line-height: 1.2;">
            {ai['user_name']}
        </div>
        <div style="display: flex; gap: 24px; margin-top: 18px; flex-wrap: wrap;">
            <div>
                <div style="font-size: 0.7rem; opacity: 0.75; letter-spacing: 0.08em;">HOLLAND CODE</div>
                <div style="font-size: 1.8rem; font-weight: 800; letter-spacing: 0.05em;">{ai['riasec_profile_code']}</div>
            </div>
            <div>
                <div style="font-size: 0.7rem; opacity: 0.75; letter-spacing: 0.08em;">PRIMARY MATCH</div>
                <div style="font-size: 1.8rem; font-weight: 800;">{ai['primary_career']['match_score']}%</div>
            </div>
            <div>
                <div style="font-size: 0.7rem; opacity: 0.75; letter-spacing: 0.08em;">SECONDARY MATCH</div>
                <div style="font-size: 1.8rem; font-weight: 800;">{ai['secondary_career']['match_score']}%</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# RIASEC interpretation card
st.markdown(
    f"""
    <div style="
        background: #F8FAFC;
        border-left: 4px solid #4F46E5;
        padding: 16px 20px;
        border-radius: 6px;
        margin-bottom: 16px;
    ">
        <div style="color: #4F46E5; font-size: 0.75rem; font-weight: 700; letter-spacing: 0.08em;">
            🧠 RIASEC INTERPRETATION
        </div>
        <div style="color: #0F172A; font-size: 0.95rem; margin-top: 6px; line-height: 1.55;">
            {ai['riasec_interpretation']}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Summary card
st.markdown(
    f"""
    <div style="
        background: #EDE9FE;
        border-left: 4px solid #7C3AED;
        padding: 16px 20px;
        border-radius: 6px;
        margin-bottom: 24px;
    ">
        <div style="color: #7C3AED; font-size: 0.75rem; font-weight: 700; letter-spacing: 0.08em;">
            📌 OVERALL SUMMARY
        </div>
        <div style="color: #0F172A; font-size: 0.95rem; margin-top: 6px; line-height: 1.55;">
            {ai['overall_summary']}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# RIASEC RADAR CHART
# ============================================================

scores = st.session_state.riasec_result["scores"]
dimensions = ["Realistic", "Investigative", "Artistic", "Social", "Enterprising", "Conventional"]
values = [
    scores["realistic"], scores["investigative"], scores["artistic"],
    scores["social"], scores["enterprising"], scores["conventional"],
]

# Build the radar — close the polygon by repeating the first value
radar_values = values + [values[0]]
radar_labels = dimensions + [dimensions[0]]

fig = go.Figure()
fig.add_trace(go.Scatterpolar(
    r=radar_values,
    theta=radar_labels,
    fill="toself",
    fillcolor="rgba(79, 70, 229, 0.25)",
    line=dict(color="#4F46E5", width=2.5),
    marker=dict(size=8, color="#4F46E5"),
    name="Your profile",
    hovertemplate="<b>%{theta}</b><br>Score: %{r}/100<extra></extra>",
))

fig.update_layout(
    polar=dict(
        radialaxis=dict(
            visible=True,
            range=[0, 100],
            tickfont=dict(size=10, color="#64748B"),
            gridcolor="#E2E8F0",
        ),
        angularaxis=dict(
            tickfont=dict(size=12, color="#0F172A", family="sans-serif"),
            gridcolor="#E2E8F0",
        ),
        bgcolor="#F8FAFC",
    ),
    showlegend=False,
    height=420,
    margin=dict(l=60, r=60, t=30, b=30),
    paper_bgcolor="white",
)

col_chart, col_legend = st.columns([3, 2])
with col_chart:
    st.markdown("#### 📊 Your RIASEC Profile")
    st.plotly_chart(fig, use_container_width=True)

with col_legend:
    st.markdown("#### 🏆 Top 3 Strengths")
    score_df = pd.DataFrame({"Dimension": dimensions, "Score": values})
    top_3 = score_df.sort_values("Score", ascending=False).head(3)

    medals = ["🥇", "🥈", "🥉"]
    for i, (_, row) in enumerate(top_3.iterrows()):
        st.markdown(
            f"""
            <div style="
                background: #F8FAFC;
                border-left: 4px solid #4F46E5;
                padding: 14px 18px;
                margin-bottom: 10px;
                border-radius: 6px;
            ">
                <div style="color: #64748B; font-size: 0.75rem; font-weight: 600; letter-spacing: 0.05em;">
                    {medals[i]} RANK {i + 1}
                </div>
                <div style="color: #0F172A; font-size: 1.25rem; font-weight: 700; margin-top: 2px;">
                    {row['Dimension']}
                </div>
                <div style="color: #4F46E5; font-size: 1.5rem; font-weight: 800; margin-top: 4px;">
                    {row['Score']}<span style="color: #94A3B8; font-size: 0.9rem; font-weight: 500;">/100</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("---")

# ============================================================
# CAREER RECOMMENDATIONS (TABBED)
# ============================================================

def render_career(career: dict):
    """Render one full career recommendation card."""
    # Hero card with gradient background
    match = career["match_score"]
    match_color = "#10B981" if match >= 80 else ("#F59E0B" if match >= 60 else "#EF4444")

    st.markdown(f"""
    <div class="match-card">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <div style="opacity: 0.85; font-size: 13px; letter-spacing: 1px;">CAREER MATCH</div>
                <h2 style="margin: 0;">{career['career_title']}</h2>
            </div>
            <div style="text-align: right;">
                <div class="match-score">{match}<span style="font-size: 1.5rem; opacity: 0.8;">/100</span></div>
                <div style="opacity: 0.85; font-size: 13px;">MATCH SCORE</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 🎯 Why this fits you")
    st.write(career["fit_reasoning"])

    st.markdown("### 🌅 A day in the life")
    st.write(career["day_in_the_life"])

    # Skills breakdown
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("#### 💪 Your existing strengths")
        for s in career["your_existing_strengths"]:
            st.markdown(f"- ✅ {s}")
    with col2:
        st.markdown("#### 📚 Required skills")
        for s in career["required_skills"]:
            st.markdown(f"- {s}")
    with col3:
        st.markdown("#### 🎯 Critical skill gaps")
        for s in career["critical_skill_gaps"]:
            st.markdown(f"- ⚠️ {s}")

    st.markdown("---")

    # Courses
    st.markdown("### 📖 Recommended Courses")
    for course in career["recommended_courses"]:
        priority_color = {
            "Must-do": "🔴",
            "Highly recommended": "🟡",
            "Optional": "🟢",
        }.get(course["priority"], "⚪")

        with st.expander(f"{priority_color} **{course['title']}** — {course['platform']} ({course['cost_inr']})"):
            st.markdown(f"**Duration:** {course['duration']}")
            st.markdown(f"**Priority:** {course['priority']}")
            st.markdown(f"**Why:** {course['why_recommended']}")
            if course.get("url"):
                st.markdown(f"🔗 [Open course]({course['url']})")

    # Certifications
    if career.get("recommended_certifications"):
        st.markdown("### 🏆 Worthwhile Certifications")
        for cert in career["recommended_certifications"]:
            with st.expander(f"**{cert['name']}** — {cert['provider']} ({cert['estimated_cost_inr']})"):
                st.write(cert["value_in_market"])

    # Roadmap
    st.markdown("### 🗺 Your 12-month Roadmap")
    for milestone in career["roadmap"]:
        with st.expander(f"📅 **{milestone['timeframe']}**", expanded=True):
            st.markdown("**Goals:**")
            for g in milestone["goals"]:
                st.markdown(f"- {g}")
            st.markdown("**Deliverables:**")
            for d in milestone["deliverables"]:
                st.markdown(f"- 📦 {d}")

    # Salary + companies
    st.markdown("### 💰 Compensation in India")
    sal = career["salary_range_inr"]
    sc1, sc2, sc3 = st.columns(3)
    sc1.metric("Entry-level", sal["entry"])
    sc2.metric("Mid-level (3-5 yrs)", sal["mid"])
    sc3.metric("Senior (8+ yrs)", sal["senior"])

    st.markdown("### 🏢 Top Hiring Companies in India")
    st.markdown(" · ".join(f"**{c}**" for c in career["top_hiring_companies_india"]))

    # Outlook + challenges
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("### 📈 Career Growth Outlook")
        st.success(career["career_growth_outlook"])
    with col_b:
        st.markdown("### ⚠️ Potential Challenges")
        for c in career["potential_challenges"]:
            st.markdown(f"- {c}")


tab1, tab2, tab3 = st.tabs([
    f"🥇 PRIMARY: {ai['primary_career']['career_title']}",
    f"🥈 SECONDARY: {ai['secondary_career']['career_title']}",
    "⚡ Quick Wins & Long-Term Advice",
])

with tab1:
    render_career(ai["primary_career"])

with tab2:
    render_career(ai["secondary_career"])

with tab3:
    st.markdown("### ⚡ Quick Wins (do these THIS WEEK)")
    for win in ai["quick_wins"]:
        st.markdown(f"- ✨ {win}")

    st.markdown("### 🔭 Long-term Advice")
    st.info(ai["long_term_advice"])

# ============================================================
# ACTIONS
# ============================================================

st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("🔄 Retake Assessment", use_container_width=True):
        # Reset session state
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.switch_page("app.py")

with col2:
    # Generate PDF on demand
    if st.button("📄 Download PDF Report", type="primary", use_container_width=True):
        with st.spinner("📝 Generating your PDF report..."):
            try:
                pdf_payload = {
                    "report": ai,
                    "riasec_scores": st.session_state.riasec_result["scores"],
                }
                pdf_response = requests.post(
                    f"{API_BASE}/assessment/pdf",
                    json=pdf_payload,
                    timeout=60,
                )
                pdf_response.raise_for_status()
                st.session_state.pdf_bytes = pdf_response.content
            except Exception as e:
                st.error(f"PDF generation failed: {e}")

    # Once generated, show the actual download button
    if "pdf_bytes" in st.session_state and st.session_state.pdf_bytes:
        st.download_button(
            "💾 Save PDF to device",
            data=st.session_state.pdf_bytes,
            file_name=f"career_report_{ai['user_name'].replace(' ', '_')}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

with col3:
    if st.button("📜 View Past Assessments", use_container_width=True):
        st.switch_page("pages/8_📜_History.py")