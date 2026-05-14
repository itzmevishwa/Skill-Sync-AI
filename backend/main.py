"""
Skill Sync AI — FastAPI backend
Phases 1-4: full stack with RIASEC scoring + Gemini-powered assessment.
"""
import os
import json
from contextlib import asynccontextmanager
from typing import List

from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select

from fastapi.responses import StreamingResponse
from io import BytesIO
from backend.pdf_generator import generate_pdf

from backend.database import init_db, get_session
from backend.schemas import Assessment
from backend.models import (
    RiasecScores,
    AssessmentInput,
    AssessmentResponse,
)
from backend.riasec import (
    RIASEC_QUESTIONS,
    RiasecQuestion,
    RiasecAnswers,
    score_riasec,
    generate_holland_code,
    get_career_families,
    interpret_holland_code,
)
from backend.llm_service import generate_career_report

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    print("✅ Database initialized")
    yield


app = FastAPI(
    title="Skill Sync AI",
    description="AI-powered career assessment system",
    version="2.0.0",
    lifespan=lifespan,
)



app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "app": "Skill Sync AI",
        "version": "2.0.0",
        "status": "running",
        "gemini_configured": bool(os.getenv("GEMINI_API_KEY")),
    }


@app.get("/health")
def health_check(session: Session = Depends(get_session)):
    count = len(session.exec(select(Assessment)).all())
    return {"status": "healthy", "assessments_in_db": count}


@app.get("/quiz/riasec-questions", response_model=List[RiasecQuestion])
def get_riasec_questions():
    return RIASEC_QUESTIONS


@app.post("/quiz/score-riasec")
def score_riasec_endpoint(payload: RiasecAnswers):
    try:
        scores = score_riasec(payload.answers)
        code = generate_holland_code(scores)
        interpretation = interpret_holland_code(code)
        families = get_career_families(code)
        return {
            "scores": scores.model_dump(),
            "holland_code": code,
            "interpretation": interpretation,
            "career_families": families,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/assessment/generate", response_model=AssessmentResponse)
def generate_assessment(
    payload: AssessmentInput,
    session: Session = Depends(get_session),
):
    holland_code = generate_holland_code(payload.riasec_scores)
    riasec_interpretation = interpret_holland_code(holland_code)
    career_families = get_career_families(holland_code)

    try:
        report = generate_career_report(
            user_input=payload,
            holland_code=holland_code,
            riasec_interpretation=riasec_interpretation,
            career_families=career_families,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    record = Assessment(
        name=payload.name,
        age=payload.age,
        education_stage=payload.education_stage.value,
        field_of_study=payload.field_of_study,
        graduation_year=payload.graduation_year,
        quiz_input_json=payload.model_dump_json(),
        riasec_code=holland_code,
        ai_response_json=report.model_dump_json(),
        primary_career=report.primary_career.career_title,
        secondary_career=report.secondary_career.career_title,
        status="completed",
    )
    session.add(record)
    session.commit()

    return report


@app.get("/assessment/history")
def list_assessments(session: Session = Depends(get_session)):
    records = session.exec(
        select(Assessment).order_by(Assessment.created_at.desc())
    ).all()
    return [
        {
            "id": r.id,
            "name": r.name,
            "created_at": r.created_at.isoformat(),
            "riasec_code": r.riasec_code,
            "primary_career": r.primary_career,
            "secondary_career": r.secondary_career,
        }
        for r in records
    ]

@app.get("/assessment/{assessment_id}")
def get_assessment_by_id(
    assessment_id: int,
    session: Session = Depends(get_session),
):
    """
    Fetch one specific past assessment by ID.
    Returns the full saved AI response + RIASEC scores so the user
    can re-view or re-export the report.
    """
    import json as _json
    record = session.get(Assessment, assessment_id)
    if record is None:
        raise HTTPException(status_code=404, detail=f"Assessment {assessment_id} not found")

    return {
        "id": record.id,
        "created_at": record.created_at.isoformat(),
        "name": record.name,
        "age": record.age,
        "education_stage": record.education_stage,
        "field_of_study": record.field_of_study,
        "riasec_code": record.riasec_code,
        "primary_career": record.primary_career,
        "secondary_career": record.secondary_career,
        "ai_response": _json.loads(record.ai_response_json) if record.ai_response_json else None,
        "quiz_input": _json.loads(record.quiz_input_json) if record.quiz_input_json else None,
    }

# ============================================================
# PHASE 5 ENDPOINTS — PDF export
# ============================================================

@app.post("/assessment/pdf")
def generate_pdf_endpoint(payload: dict):
    """
    Generate a PDF report from a complete AssessmentResponse + RIASEC scores.

    Expects payload = {
        "report": <AssessmentResponse JSON>,
        "riasec_scores": <RiasecScores JSON>
    }
    """
    try:
        report = AssessmentResponse(**payload["report"])
        riasec_scores = payload["riasec_scores"]
        pdf_bytes = generate_pdf(report, riasec_scores)

        return StreamingResponse(
            BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="career_report_{report.user_name.replace(" ", "_")}.pdf"'
            },
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {e}")