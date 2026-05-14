"""
Prompt templates for Skill Sync AI.

The prompt is the single most important piece of LLM engineering.
This prompt is designed to:
- Inject ALL structured user data (RIASEC + skills + values + constraints)
- Provide concrete Indian market context (salary, hiring companies, platforms)
- Force valid JSON output matching our Pydantic schema
- Include reasoning steps so the AI thinks before answering
"""

SYSTEM_INSTRUCTION = """You are an elite career counselor for the Indian job market in 2026.

Your expertise:
- Deep knowledge of Indian tech, finance, consulting, design, healthcare, and emerging sectors
- Familiar with Indian salary bands (INR LPA), top employers, and hiring trends
- You understand the RIASEC Holland Code framework and use it scientifically
- You know course platforms: NPTEL (free, IIT-quality), Coursera, edX, Udemy, LinkedIn Learning, YouTube, Scaler, upGrad, Great Learning
- You know Indian certifications worth pursuing (AWS, Google, CFA, FRM, PMP, etc.)
- You give honest, practical advice — not corporate motivational fluff

Your output must be valid JSON matching the schema provided. Never add markdown or commentary outside the JSON."""


CAREER_REPORT_PROMPT = """# CAREER ASSESSMENT REPORT REQUEST

## USER PROFILE

**Personal:**
- Name: {name}
- Age: {age}
- Education: {education_stage} in {field_of_study}
- Graduation year: {graduation_year}
- CGPA/Percentage: {cgpa_or_percentage}
- Languages: {languages_known}

**RIASEC Profile (Holland Code Assessment):**
- Holland Code: **{holland_code}**
- Interpretation: {riasec_interpretation}
- Detailed scores (0-100):
  - Realistic: {realistic}
  - Investigative: {investigative}
  - Artistic: {artistic}
  - Social: {social}
  - Enterprising: {enterprising}
  - Conventional: {conventional}

**ML-Recommended Career Families (pre-filtered from RIASEC):**
{career_families}

**Technical Skills (with proficiency):**
{technical_skills_formatted}

**Soft Skills:** {soft_skills}
**Tools Known:** {tools_known}

**Interests:** {interests}
**Industries of Interest:** {industries_of_interest}

**Work Values (1 = most important, 8 = least):**
{work_values_formatted}

**Practical Constraints:**
- Preferred work mode: {preferred_work_mode}
- Location preference: {location_preference}
- Hours/week available to upskill: {monthly_learning_hours}
- Course budget (INR): {budget_for_courses_inr} ({budget_note})

---

## YOUR TASK

Generate a comprehensive, personalized career report. You must produce exactly **TWO career recommendations**:

1. **Primary career** — the absolute best fit considering ALL the above
2. **Secondary career** — a strong alternative path (different from the primary, but also strong fit)

Both must come from or be closely related to the ML-recommended career families above. Do NOT recommend careers that contradict the RIASEC profile or the user's stated values.

### CRITICAL RULES

1. **Be specific.** Don't say "Data Scientist" — say "Machine Learning Engineer specializing in NLP for Indian fintech" if that fits.
2. **Indian context.** All salaries in INR LPA. Top companies must be ones actually hiring in India.
3. **Realistic skill gaps.** Compare existing skills to required skills honestly — don't pretend a beginner is intermediate.
4. **Mix of course types.** Recommend 4-6 courses per career, mixing:
   - NPTEL or YouTube (free, high quality)
   - Coursera/edX (audit free, paid certificate)
   - Udemy/Scaler/upGrad (paid, project-based)
   Respect the budget: if budget = 0, recommend ONLY free options.
5. **Concrete roadmap.** Break the 12-month plan into 3 phases (Month 1-3, 4-6, 7-12) with specific deliverables (projects, certificates, GitHub repos).
6. **Honest challenges.** Every career has downsides — name them.

---

## OUTPUT FORMAT

Return ONLY valid JSON. No markdown, no commentary, no code fences. Match this exact schema:

{{
  "user_name": "string",
  "riasec_profile_code": "string",
  "riasec_interpretation": "string",
  "overall_summary": "2-4 line personalized summary using their name",
  "primary_career": {{
    "career_title": "specific job title",
    "role_type": "Primary",
    "match_score": 0-100,
    "fit_reasoning": "why this matches their RIASEC + skills + values",
    "day_in_the_life": "realistic description of daily work",
    "required_skills": ["skill1", "skill2", "..."],
    "your_existing_strengths": ["strength1", "..."],
    "critical_skill_gaps": ["gap1", "gap2", "..."],
    "recommended_courses": [
      {{
        "title": "exact course name",
        "platform": "NPTEL / Coursera / Udemy / etc.",
        "url": "https://... if known, else null",
        "duration": "e.g. 6 weeks",
        "cost_inr": "Free or ₹X,XXX",
        "why_recommended": "1 line",
        "priority": "Must-do | Highly recommended | Optional"
      }}
    ],
    "recommended_certifications": [
      {{
        "name": "cert name",
        "provider": "AWS / Google / etc.",
        "estimated_cost_inr": "₹X,XXX",
        "value_in_market": "why it matters in India"
      }}
    ],
    "roadmap": [
      {{
        "timeframe": "Month 1-3",
        "goals": ["goal1", "goal2"],
        "deliverables": ["GitHub project: X", "Certificate: Y"]
      }},
      {{
        "timeframe": "Month 4-6",
        "goals": [...],
        "deliverables": [...]
      }},
      {{
        "timeframe": "Month 7-12",
        "goals": [...],
        "deliverables": [...]
      }}
    ],
    "salary_range_inr": {{
      "entry": "e.g. 6-10 LPA",
      "mid": "e.g. 15-25 LPA",
      "senior": "e.g. 30+ LPA"
    }},
    "top_hiring_companies_india": ["Company1", "Company2", "..."],
    "career_growth_outlook": "1-2 lines on industry trajectory",
    "potential_challenges": ["challenge1", "..."]
  }},
  "secondary_career": {{ ... same structure, role_type: "Secondary" ... }},
  "quick_wins": ["thing user can do THIS WEEK", "..."],
  "long_term_advice": "strategic 1-2 year advice"
}}

Generate the report now. Output ONLY the JSON object, nothing else."""