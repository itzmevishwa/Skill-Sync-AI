"""Page 8 — Past Assessments history view."""
import streamlit as st
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import requests
from shared import (
    init_session_state,
    inject_css,
    render_theme_toggle,
    page_header,
    api_get,
    API_BASE,
)

st.set_page_config(page_title="History | Skill Sync AI", page_icon="📜", layout="wide")
init_session_state()
render_theme_toggle()
inject_css()


page_header(
    "📜 Past Assessments",
    "Your complete career assessment history — view, compare, and re-export."
)


# ============================================================
# LOAD HISTORY FROM BACKEND
# ============================================================

with st.spinner("Loading your assessment history..."):
    history = api_get("/assessment/history")


if not history:
    # Empty state
    st.info("📭 You haven't completed any assessments yet.")
    st.markdown(
        """
        Once you complete a career assessment, it will be saved here automatically.
        You'll be able to:
        - 🔍 Re-view any past report
        - 📥 Re-download PDFs
        - 📊 Compare results across different attempts
        """
    )

    if st.button("🚀 Take Your First Assessment", type="primary"):
        st.switch_page("app.py")
    st.stop()


# ============================================================
# STATS SUMMARY
# ============================================================

total = len(history)
unique_codes = len({h["riasec_code"] for h in history if h["riasec_code"]})

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("📋 Total Assessments", total)
with col2:
    st.metric("🧠 Unique Holland Codes", unique_codes)
with col3:
    latest = history[0]["created_at"][:10] if history else "—"
    st.metric("📅 Latest Assessment", latest)

st.markdown("---")


# ============================================================
# RENDER ASSESSMENT CARDS
# ============================================================

st.markdown(f"### 🗂 Showing {total} assessment{'s' if total != 1 else ''}")


def format_date(iso_string: str) -> str:
    """Convert ISO timestamp to friendly format like '14 May 2026, 14:54'."""
    try:
        dt = datetime.fromisoformat(iso_string)
        return dt.strftime("%d %b %Y · %H:%M")
    except Exception:
        return iso_string[:16]


def view_assessment(assessment_id: int):
    """Load a past assessment into session state and navigate to Results."""
    try:
        with st.spinner("Loading report..."):
            data = api_get(f"/assessment/{assessment_id}")

        # Load saved AI response + RIASEC scores back into session state
        st.session_state.ai_response = data["ai_response"]

        # Reconstruct riasec_result from saved data
        quiz_input = data.get("quiz_input") or {}
        st.session_state.riasec_result = {
            "scores": quiz_input.get("riasec_scores", {}),
            "holland_code": data["riasec_code"],
            "interpretation": data["ai_response"].get("riasec_interpretation", ""),
            "career_families": [],
        }

        # Restore minimum profile fields so the Results page header works
        st.session_state.name = data["name"]
        st.session_state.age = data["age"]

        st.success(f"Loaded report from {format_date(data['created_at'])}")
        st.switch_page("pages/7_📊_Results.py")

    except Exception as e:
        st.error(f"Failed to load assessment: {e}")


def download_assessment_pdf(assessment_id: int):
    """Re-generate the PDF for a past assessment."""
    try:
        with st.spinner("Generating PDF..."):
            # Fetch the full saved record
            data = api_get(f"/assessment/{assessment_id}")
            ai = data["ai_response"]
            quiz_input = data.get("quiz_input") or {}
            riasec_scores = quiz_input.get("riasec_scores", {})

            # Call the PDF endpoint
            response = requests.post(
                f"{API_BASE}/assessment/pdf",
                json={"report": ai, "riasec_scores": riasec_scores},
                timeout=60,
            )
            response.raise_for_status()
            # Store bytes in session state for the download button below
            st.session_state[f"past_pdf_{assessment_id}"] = response.content
    except Exception as e:
        st.error(f"PDF generation failed: {e}")


# Display each assessment as a card
for item in history:
    aid = item["id"]
    pdf_key = f"past_pdf_{aid}"

    with st.container():
        # Card-style markdown
        st.markdown(
            f"""
            <div style="
                background: var(--secondary-bg, rgba(248, 250, 252, 0.5));
                border: 1px solid rgba(124, 58, 237, 0.2);
                border-left: 4px solid #7C3AED;
                border-radius: 12px;
                padding: 18px 22px;
                margin-bottom: 14px;
            ">
                <div style="display: flex; justify-content: space-between; flex-wrap: wrap; gap: 12px;">
                    <div>
                        <div style="font-size: 0.72rem; color: #7C3AED; font-weight: 700; letter-spacing: 0.1em;">
                            ASSESSMENT #{aid}
                        </div>
                        <div style="font-size: 1.3rem; font-weight: 700; margin: 2px 0;">
                            🎯 {item['name']}
                        </div>
                        <div style="font-size: 0.85rem; opacity: 0.75;">
                            📅 {format_date(item['created_at'])}
                        </div>
                    </div>
                    <div style="text-align: right;">
                        <div style="font-size: 0.7rem; opacity: 0.65; letter-spacing: 0.08em;">HOLLAND CODE</div>
                        <div style="font-size: 1.6rem; font-weight: 800; color: #7C3AED;">{item['riasec_code']}</div>
                    </div>
                </div>
                <div style="margin-top: 12px; display: flex; gap: 18px; flex-wrap: wrap;">
                    <div>
                        <div style="font-size: 0.7rem; opacity: 0.6; letter-spacing: 0.06em;">🥇 PRIMARY</div>
                        <div style="font-weight: 600;">{item.get('primary_career') or '—'}</div>
                    </div>
                    <div>
                        <div style="font-size: 0.7rem; opacity: 0.6; letter-spacing: 0.06em;">🥈 SECONDARY</div>
                        <div style="font-weight: 600;">{item.get('secondary_career') or '—'}</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Action buttons
        action_cols = st.columns([1, 1, 1, 3])

        with action_cols[0]:
            if st.button("🔍 View Report", key=f"view_{aid}", use_container_width=True):
                view_assessment(aid)

        with action_cols[1]:
            if st.button("📄 Make PDF", key=f"pdf_{aid}", use_container_width=True):
                download_assessment_pdf(aid)

        with action_cols[2]:
            if pdf_key in st.session_state and st.session_state[pdf_key]:
                st.download_button(
                    "💾 Save PDF",
                    data=st.session_state[pdf_key],
                    file_name=f"career_report_{item['name'].replace(' ', '_')}_{aid}.pdf",
                    mime="application/pdf",
                    key=f"download_{aid}",
                    use_container_width=True,
                )

        st.markdown("")  # small spacer between cards


# ============================================================
# FOOTER ACTION
# ============================================================

st.markdown("---")
col_a, col_b, col_c = st.columns([1, 2, 1])
with col_b:
    if st.button("🚀 Start New Assessment", type="primary", use_container_width=True):
        # Clear session, start fresh
        keys_to_clear = ["ai_response", "riasec_answers", "riasec_result"]
        for k in keys_to_clear:
            if k in st.session_state:
                st.session_state[k] = None if k != "riasec_answers" else {}
        st.switch_page("app.py")