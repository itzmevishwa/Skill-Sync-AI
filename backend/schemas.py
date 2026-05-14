"""
SQLModel database table definitions.
SQLModel combines SQLAlchemy (database) + Pydantic (validation) in one class.
"""
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class Assessment(SQLModel, table=True):
    """Stores one complete assessment submission + AI results."""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # User info
    name: str
    age: int
    education_stage: str
    field_of_study: str
    graduation_year: int
    
    # Raw inputs stored as JSON strings (easier than 20 columns)
    quiz_input_json: str  # full AssessmentInput as JSON
    riasec_code: str  # e.g., "IAR"
    
    # AI output stored as JSON string
    ai_response_json: Optional[str] = None
    
    # Metadata
    primary_career: Optional[str] = None  # quick lookup column
    secondary_career: Optional[str] = None
    status: str = Field(default="completed")  # pending / completed / failed