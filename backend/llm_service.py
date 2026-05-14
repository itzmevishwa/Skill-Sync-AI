"""
LLM service layer — handles all Gemini API interactions.

Responsibilities:
- Build the prompt from user data
- Call Gemini with structured output mode
- Validate the response against our Pydantic schema
- Retry on transient errors
- Return a validated AssessmentResponse or raise a clean error
"""
import os
import json
import time
from typing import List
from dotenv import load_dotenv
from google import genai
from google.genai import types

from backend.models import AssessmentInput, AssessmentResponse
from backend.prompts import SYSTEM_INSTRUCTION, CAREER_REPORT_PROMPT


# Make sure .env is loaded before reading the key
load_dotenv()

_API_KEY = os.getenv("GEMINI_API_KEY")
if not _API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is not set. Add it to your .env file at the project root."
    )

# Initialize the Gemini client once (module-level)
_client = genai.Client(api_key=_API_KEY)

MODEL_NAME = "gemini-2.5-flash"
MAX_RETRIES = 2


def _format_technical_skills(skills: List[dict]) -> str:
    """Format technical skills as a readable bulleted list."""
    if not skills:
        return "(none listed)"
    return "\n".join(f"  - {s['name']} ({s['proficiency']})" for s in skills)


def _format_work_values(values: dict) -> str:
    """Format work values sorted by rank (1 = most important first)."""
    sorted_values = sorted(values.items(), key=lambda x: x[1])
    return "\n".join(f"  {rank}. {key.replace('_', ' ').title()}" for key, rank in sorted_values)


def _format_career_families(families: List[str]) -> str:
    return ", ".join(families) if families else "(none pre-filtered)"


def build_prompt(
    user_input: AssessmentInput,
    holland_code: str,
    riasec_interpretation: str,
    career_families: List[str],
) -> str:
    """Inject all user data into the master prompt template."""
    budget = user_input.budget_for_courses_inr
    budget_note = "free resources only" if budget == 0 else f"can spend up to ₹{budget:,}"

    technical_skills_formatted = _format_technical_skills(
        [s.model_dump() for s in user_input.technical_skills]
    )
    work_values_formatted = _format_work_values(user_input.work_values.model_dump())

    return CAREER_REPORT_PROMPT.format(
        name=user_input.name,
        age=user_input.age,
        education_stage=user_input.education_stage.value,
        field_of_study=user_input.field_of_study,
        graduation_year=user_input.graduation_year,
        cgpa_or_percentage=user_input.cgpa_or_percentage or "Not provided",
        languages_known=", ".join(user_input.languages_known) or "Not specified",
        holland_code=holland_code,
        riasec_interpretation=riasec_interpretation,
        realistic=user_input.riasec_scores.realistic,
        investigative=user_input.riasec_scores.investigative,
        artistic=user_input.riasec_scores.artistic,
        social=user_input.riasec_scores.social,
        enterprising=user_input.riasec_scores.enterprising,
        conventional=user_input.riasec_scores.conventional,
        career_families=_format_career_families(career_families),
        technical_skills_formatted=technical_skills_formatted,
        soft_skills=", ".join(user_input.soft_skills) or "(none listed)",
        tools_known=", ".join(user_input.tools_known) or "(none listed)",
        interests=", ".join(user_input.interests),
        industries_of_interest=", ".join(user_input.industries_of_interest) or "(none specified)",
        work_values_formatted=work_values_formatted,
        preferred_work_mode=user_input.preferred_work_mode.value,
        location_preference=user_input.location_preference,
        monthly_learning_hours=user_input.monthly_learning_hours,
        budget_for_courses_inr=budget,
        budget_note=budget_note,
    )


def generate_career_report(
    user_input: AssessmentInput,
    holland_code: str,
    riasec_interpretation: str,
    career_families: List[str],
) -> AssessmentResponse:
    """
    Main entry: build prompt, call Gemini, validate, return.
    Retries up to MAX_RETRIES times on transient errors.
    """
    prompt = build_prompt(user_input, holland_code, riasec_interpretation, career_families)

    last_error = None
    for attempt in range(MAX_RETRIES + 1):
        try:
            response = _client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    response_mime_type="application/json",
                    temperature=0.7,
                    max_output_tokens=8000,
                ),
            )

            # Parse and validate
            raw_text = response.text.strip()
            data = json.loads(raw_text)
            validated = AssessmentResponse(**data)
            return validated

        except json.JSONDecodeError as e:
            last_error = f"LLM returned invalid JSON: {e}"
        except Exception as e:
            last_error = f"LLM error: {type(e).__name__}: {e}"

        # Backoff before retry
        if attempt < MAX_RETRIES:
            time.sleep(2 ** attempt)

    raise RuntimeError(f"Failed to generate career report after {MAX_RETRIES + 1} attempts. {last_error}")