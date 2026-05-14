"""
Pydantic models for Skill Sync AI.

These define the SHAPE of data flowing through the system:
- Input models: what the user submits (validated by FastAPI automatically)
- Output models: what the LLM returns (validated when we parse the response)

Enums lock down free-text fields so the LLM and DB never see garbage values.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict
from enum import Enum


# ============================================================
# ENUMS — controlled vocabulary for dropdowns and validation
# ============================================================

class EducationStage(str, Enum):
    CLASS_12 = "12th Grade"
    DIPLOMA = "Diploma"
    UNDERGRAD_ONGOING = "Undergraduate (Ongoing)"
    UNDERGRAD_COMPLETED = "Undergraduate (Completed)"
    POSTGRAD_ONGOING = "Postgraduate (Ongoing)"
    POSTGRAD_COMPLETED = "Postgraduate (Completed)"
    WORKING_PROFESSIONAL = "Working Professional"


class WorkMode(str, Enum):
    REMOTE = "Remote"
    HYBRID = "Hybrid"
    ONSITE = "Onsite"
    FLEXIBLE = "Flexible / No preference"


class ProficiencyLevel(str, Enum):
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"
    EXPERT = "Expert"


# ============================================================
# INPUT MODELS — what the user submits from the frontend
# ============================================================

class SkillEntry(BaseModel):
    """One skill with the user's self-rated proficiency."""
    name: str = Field(..., min_length=1, max_length=80)
    proficiency: ProficiencyLevel


class RiasecScores(BaseModel):
    """
    Holland Code RIASEC scores — the scientific backbone of the assessment.
    Each dimension is scored 0-100 based on quiz answers.
    
    R = Realistic (hands-on, practical, mechanical)
    I = Investigative (analytical, scientific, research)
    A = Artistic (creative, expressive, unstructured)
    S = Social (helping, teaching, communicating)
    E = Enterprising (leadership, persuasion, business)
    C = Conventional (organized, detail-oriented, systematic)
    """
    realistic: int = Field(..., ge=0, le=100)
    investigative: int = Field(..., ge=0, le=100)
    artistic: int = Field(..., ge=0, le=100)
    social: int = Field(..., ge=0, le=100)
    enterprising: int = Field(..., ge=0, le=100)
    conventional: int = Field(..., ge=0, le=100)


class WorkValues(BaseModel):
    """
    Each value is ranked 1-8 where 1 = most important to the user.
    All 8 ranks must be unique (validated in the quiz UI).
    """
    salary: int = Field(..., ge=1, le=8)
    work_life_balance: int = Field(..., ge=1, le=8)
    impact: int = Field(..., ge=1, le=8)
    stability: int = Field(..., ge=1, le=8)
    creativity: int = Field(..., ge=1, le=8)
    growth: int = Field(..., ge=1, le=8)
    autonomy: int = Field(..., ge=1, le=8)
    recognition: int = Field(..., ge=1, le=8)


class AssessmentInput(BaseModel):
    """The complete payload submitted by the user at the end of the quiz."""
    
    # --- Section A: Personal & Background ---
    name: str = Field(..., min_length=1, max_length=100)
    age: int = Field(..., ge=15, le=60)
    email: Optional[str] = None  # optional for now, useful for PDF export later
    
    education_stage: EducationStage
    field_of_study: str = Field(..., max_length=120, description="e.g. B.Tech CSE, B.Com")
    cgpa_or_percentage: Optional[str] = Field(None, max_length=20)
    graduation_year: int = Field(..., ge=2015, le=2035)
    languages_known: List[str] = Field(default_factory=list)
    
    # --- Section B: Aptitude (RIASEC) ---
    riasec_scores: RiasecScores
    
    # --- Section C: Skills inventory ---
    technical_skills: List[SkillEntry] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    tools_known: List[str] = Field(default_factory=list)
    
    # --- Section D: Interests ---
    interests: List[str] = Field(..., min_length=1)
    industries_of_interest: List[str] = Field(default_factory=list)
    
    # --- Section E: Work values ---
    work_values: WorkValues
    
    # --- Section F: Constraints ---
    preferred_work_mode: WorkMode
    location_preference: str = Field(..., max_length=120)
    monthly_learning_hours: int = Field(..., ge=0, le=80, description="Hours/week to upskill")
    budget_for_courses_inr: int = Field(0, ge=0, description="0 means free resources only")


# ============================================================
# OUTPUT MODELS — what the LLM returns (validated on parse)
# ============================================================

class Course(BaseModel):
    """A recommended learning resource."""
    title: str
    platform: str = Field(..., description="Coursera, NPTEL, Udemy, edX, YouTube, etc.")
    url: Optional[str] = None
    duration: str = Field(..., description="e.g. '6 weeks', '40 hours'")
    cost_inr: str = Field(..., description="e.g. 'Free', '₹3,500', '₹0 audit / ₹4,200 cert'")
    why_recommended: str
    priority: Literal["Must-do", "Highly recommended", "Optional"]


class Certification(BaseModel):
    """An industry certification worth pursuing."""
    name: str
    provider: str
    estimated_cost_inr: str
    value_in_market: str = Field(..., description="Why this cert matters in India")


class RoadmapMilestone(BaseModel):
    """One time-boxed chunk of the learning journey."""
    timeframe: str = Field(..., description="e.g. 'Month 1-3', 'Month 4-6'")
    goals: List[str]
    deliverables: List[str] = Field(
        ..., description="Tangible outputs: projects, certificates, portfolio pieces"
    )


class SalaryRange(BaseModel):
    """Indian salary expectations at each career stage."""
    entry: str = Field(..., description="e.g. '6-10 LPA'")
    mid: str = Field(..., description="e.g. '15-25 LPA'")
    senior: str = Field(..., description="e.g. '30+ LPA'")


class CareerRecommendation(BaseModel):
    """One full career recommendation — primary or secondary."""
    career_title: str
    role_type: Literal["Primary", "Secondary"]
    match_score: int = Field(..., ge=0, le=100)
    
    fit_reasoning: str = Field(
        ..., description="Why this career matches the user's RIASEC + skills + values"
    )
    day_in_the_life: str = Field(
        ..., description="Realistic description of daily work in this role"
    )
    
    required_skills: List[str]
    your_existing_strengths: List[str]
    critical_skill_gaps: List[str]
    
    recommended_courses: List[Course]
    recommended_certifications: List[Certification]
    
    roadmap: List[RoadmapMilestone]
    
    salary_range_inr: SalaryRange
    top_hiring_companies_india: List[str]
    
    career_growth_outlook: str
    potential_challenges: List[str]


class AssessmentResponse(BaseModel):
    """The complete AI-generated career report."""
    user_name: str
    
    # RIASEC interpretation
    riasec_profile_code: str = Field(
        ..., description="3-letter Holland code, e.g. 'IAR'"
    )
    riasec_interpretation: str = Field(
        ..., description="What this 3-letter code means for the user"
    )
    
    overall_summary: str = Field(
        ..., description="2-4 line personalized summary of the user's profile"
    )
    
    # Top 2 career recommendations
    primary_career: CareerRecommendation
    secondary_career: CareerRecommendation
    
    # Actionable advice
    quick_wins: List[str] = Field(
        ..., description="Things the user can do THIS WEEK to start moving"
    )
    long_term_advice: str = Field(
        ..., description="Strategic advice for the next 1-2 years"
    )