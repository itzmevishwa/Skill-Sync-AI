"""
RIASEC engine — Holland Code career interest assessment.

The Holland Code (1959) is the gold-standard model used by the US Department
of Labor's O*NET system, CareerExplorer, and most professional career counselors.

This module:
1. Defines the 18-question quiz (3 questions per dimension)
2. Scores user responses on a 1-5 Likert scale
3. Generates a 3-letter Holland Code (top 3 dimensions)
4. Maps Holland Codes to broad career families using a curated knowledge base
"""
from typing import Dict, List, Literal
from pydantic import BaseModel, Field
from backend.models import RiasecScores


# ============================================================
# THE 18 QUIZ QUESTIONS (3 per RIASEC dimension)
# ============================================================
# Each question is scored 1 (Strongly Disagree) to 5 (Strongly Agree)

Dimension = Literal["R", "I", "A", "S", "E", "C"]


class RiasecQuestion(BaseModel):
    id: str
    text: str
    dimension: Dimension


RIASEC_QUESTIONS: List[RiasecQuestion] = [
    # --- REALISTIC (hands-on, practical, mechanical) ---
    RiasecQuestion(id="R1", dimension="R", text="I enjoy working with my hands to build or fix things."),
    RiasecQuestion(id="R2", dimension="R", text="I prefer practical tasks over abstract theoretical work."),
    RiasecQuestion(id="R3", dimension="R", text="I like working with tools, machines, or technology."),

    # --- INVESTIGATIVE (analytical, scientific, research) ---
    RiasecQuestion(id="I1", dimension="I", text="I enjoy solving complex problems and puzzles."),
    RiasecQuestion(id="I2", dimension="I", text="I like analyzing data and finding patterns."),
    RiasecQuestion(id="I3", dimension="I", text="I'm curious about how things work and ask 'why' often."),

    # --- ARTISTIC (creative, expressive, unstructured) ---
    RiasecQuestion(id="A1", dimension="A", text="I express myself best through creative work (writing, design, music, etc.)."),
    RiasecQuestion(id="A2", dimension="A", text="I prefer flexible, unstructured environments over rigid routines."),
    RiasecQuestion(id="A3", dimension="A", text="I enjoy coming up with original ideas and concepts."),

    # --- SOCIAL (helping, teaching, communicating) ---
    RiasecQuestion(id="S1", dimension="S", text="I find it rewarding to help, teach, or mentor others."),
    RiasecQuestion(id="S2", dimension="S", text="I'm energized by working closely with people."),
    RiasecQuestion(id="S3", dimension="S", text="I'm a good listener and people often confide in me."),

    # --- ENTERPRISING (leadership, persuasion, business) ---
    RiasecQuestion(id="E1", dimension="E", text="I enjoy persuading, negotiating, or leading others."),
    RiasecQuestion(id="E2", dimension="E", text="I'm motivated by competition and achieving goals."),
    RiasecQuestion(id="E3", dimension="E", text="I'm comfortable taking risks to pursue big opportunities."),

    # --- CONVENTIONAL (organized, detail-oriented, systematic) ---
    RiasecQuestion(id="C1", dimension="C", text="I like organized tasks with clear rules and procedures."),
    RiasecQuestion(id="C2", dimension="C", text="I pay close attention to detail and accuracy."),
    RiasecQuestion(id="C3", dimension="C", text="I'm good at managing data, schedules, or records."),
]


# ============================================================
# SCORING LOGIC
# ============================================================

class RiasecAnswers(BaseModel):
    """User's answers to the 18 questions. Each answer is 1-5."""
    answers: Dict[str, int] = Field(
        ...,
        description="Map of question_id (e.g. 'R1') to score 1-5",
    )


def score_riasec(answers: Dict[str, int]) -> RiasecScores:
    """
    Convert 18 raw answers (1-5 each) into 6 dimension scores (0-100 each).

    Each dimension has 3 questions → raw score range is 3 to 15.
    We normalize to 0-100: ((raw - 3) / 12) * 100
    """
    # Initialize raw sums for each dimension
    raw_scores: Dict[str, int] = {"R": 0, "I": 0, "A": 0, "S": 0, "E": 0, "C": 0}
    counts: Dict[str, int] = {"R": 0, "I": 0, "A": 0, "S": 0, "E": 0, "C": 0}

    # Build a lookup of question_id -> dimension
    question_map = {q.id: q.dimension for q in RIASEC_QUESTIONS}

    for q_id, score in answers.items():
        if q_id not in question_map:
            raise ValueError(f"Unknown question id: {q_id}")
        if not (1 <= score <= 5):
            raise ValueError(f"Score for {q_id} must be 1-5, got {score}")
        dim = question_map[q_id]
        raw_scores[dim] += score
        counts[dim] += 1

    # Ensure all 18 questions were answered
    for dim, count in counts.items():
        if count != 3:
            raise ValueError(f"Dimension {dim} has {count} answers, expected 3")

    # Normalize each dimension to 0-100
    def normalize(raw: int) -> int:
        # raw is 3-15, normalize to 0-100
        return round(((raw - 3) / 12) * 100)

    return RiasecScores(
        realistic=normalize(raw_scores["R"]),
        investigative=normalize(raw_scores["I"]),
        artistic=normalize(raw_scores["A"]),
        social=normalize(raw_scores["S"]),
        enterprising=normalize(raw_scores["E"]),
        conventional=normalize(raw_scores["C"]),
    )


def generate_holland_code(scores: RiasecScores) -> str:
    """
    Generate the 3-letter Holland Code from RIASEC scores.
    Returns the top 3 dimensions ordered by score, e.g. 'IAR'.
    """
    dimension_scores = [
        ("R", scores.realistic),
        ("I", scores.investigative),
        ("A", scores.artistic),
        ("S", scores.social),
        ("E", scores.enterprising),
        ("C", scores.conventional),
    ]
    # Sort by score descending, take top 3
    sorted_dims = sorted(dimension_scores, key=lambda x: x[1], reverse=True)
    return "".join(dim for dim, _ in sorted_dims[:3])


# ============================================================
# CAREER FAMILY MAPPING (the "ML pre-filter")
# ============================================================
# This is a curated knowledge base mapping Holland Code letter combinations
# to broad career families. We use this to PRE-FILTER career space before
# sending to the LLM — making the LLM's job much easier and more accurate.

CAREER_FAMILIES: Dict[str, List[str]] = {
    # Single-letter dominant profiles
    "R": ["Engineering", "Skilled Trades", "Agriculture", "Military/Security", "Manufacturing"],
    "I": ["Research Science", "Data Science", "Medicine", "Software Engineering", "Academia"],
    "A": ["Design", "Writing & Content", "Performing Arts", "Architecture", "Media Production"],
    "S": ["Education", "Counseling/Therapy", "Healthcare", "Social Work", "Human Resources"],
    "E": ["Business Leadership", "Sales & Marketing", "Entrepreneurship", "Law", "Politics"],
    "C": ["Finance & Accounting", "Operations", "Data Analysis", "Administration", "Auditing"],

    # Two-letter combos (most common, very informative)
    "IR": ["Software Engineering", "Data Science", "Biomedical Research", "Robotics", "Cybersecurity"],
    "RI": ["Mechanical Engineering", "Civil Engineering", "Aerospace Engineering", "IoT Development"],
    "IA": ["UX Research", "Game Design", "AI/ML Research", "Architecture", "Product Design"],
    "AI": ["Creative Technology", "Computational Design", "Tech Journalism", "Game Development"],
    "IS": ["Medicine", "Clinical Psychology", "Public Health", "Educational Research", "Health Tech"],
    "SI": ["Nursing", "Therapy", "Teaching Sciences", "Healthcare Administration"],
    "IE": ["Tech Product Management", "Quant Finance", "Consulting", "Tech Entrepreneurship"],
    "EI": ["Investment Banking", "Strategy Consulting", "Venture Capital", "Tech Sales"],
    "IC": ["Data Engineering", "Business Intelligence", "Actuarial Science", "Research Analyst"],
    "CI": ["Financial Analysis", "Risk Management", "Compliance Tech", "Database Administration"],
    "AS": ["Education in Arts", "Art Therapy", "Community Arts", "Library Science"],
    "SA": ["Content Creator", "Communications", "PR", "Brand Storytelling"],
    "AE": ["Creative Direction", "Advertising", "Fashion Business", "Media Entrepreneurship"],
    "EA": ["Marketing", "Entertainment Business", "PR Strategy", "Influencer Management"],
    "SE": ["Sales", "Public Relations", "Recruitment", "Customer Success", "Training"],
    "ES": ["Management", "Coaching", "Non-Profit Leadership", "Hospitality Management"],
    "EC": ["Operations Management", "Project Management", "Business Operations", "Supply Chain"],
    "CE": ["Banking", "Financial Planning", "Auditing Leadership", "Compliance Management"],
    "SC": ["HR Operations", "School Administration", "Healthcare Admin", "Office Management"],
    "CS": ["Bookkeeping", "Records Management", "Admin Support", "Patient Coordination"],
    "RC": ["Quality Control", "Technical Drafting", "Lab Technician", "Logistics Coordination"],
    "CR": ["Building Inspection", "Quality Auditing", "Equipment Records", "Technical Documentation"],
    "RS": ["Physical Therapy", "Firefighting", "Outdoor Education", "Athletic Training"],
    "SR": ["Vocational Training", "Sports Coaching", "Rehabilitation Services", "Healthcare Tech"],
    "RE": ["Construction Management", "Industrial Sales", "Real Estate Development", "Field Sales"],
    "ER": ["Logistics Leadership", "Operations Entrepreneur", "Real Estate", "Industrial Management"],
    "AC": ["Editorial Work", "Technical Writing", "Curation", "Documentary Production"],
    "CA": ["Publishing Operations", "Museum Administration", "Editorial Production"],
}


def get_career_families(holland_code: str) -> List[str]:
    """
    Given a 3-letter Holland code (e.g. 'IAR'), return broad career families
    by checking the first 2 letters, then falling back to single letters.

    This is the 'ML pre-filter' — it narrows the LLM's search space.
    """
    if len(holland_code) < 2:
        return CAREER_FAMILIES.get(holland_code, [])

    # Try the 2-letter prefix first (most specific)
    two_letter = holland_code[:2]
    if two_letter in CAREER_FAMILIES:
        families = list(CAREER_FAMILIES[two_letter])
    else:
        families = []

    # Augment with single-letter matches from the top dimension
    top_letter = holland_code[0]
    for family in CAREER_FAMILIES.get(top_letter, []):
        if family not in families:
            families.append(family)

    # Add a couple from the second letter for diversity
    second_letter = holland_code[1]
    for family in CAREER_FAMILIES.get(second_letter, [])[:2]:
        if family not in families:
            families.append(family)

    return families[:8]  # cap at 8 families to keep the LLM focused


# ============================================================
# INTERPRETATIONS — human-readable explanations of Holland codes
# ============================================================

DIMENSION_NAMES: Dict[str, str] = {
    "R": "Realistic",
    "I": "Investigative",
    "A": "Artistic",
    "S": "Social",
    "E": "Enterprising",
    "C": "Conventional",
}

DIMENSION_TRAITS: Dict[str, str] = {
    "R": "practical, hands-on, results-driven",
    "I": "analytical, curious, intellectually driven",
    "A": "creative, expressive, original",
    "S": "empathetic, collaborative, people-oriented",
    "E": "ambitious, persuasive, leadership-oriented",
    "C": "organized, methodical, detail-focused",
}


def interpret_holland_code(code: str) -> str:
    """Generate a short human-readable interpretation of a Holland code."""
    if len(code) != 3:
        return "Profile incomplete."

    names = [DIMENSION_NAMES[c] for c in code]
    traits = [DIMENSION_TRAITS[c] for c in code]

    return (
        f"Your dominant profile is {names[0]}–{names[1]}–{names[2]}. "
        f"You are primarily {traits[0]}, with strong tendencies toward being "
        f"{traits[1]} and {traits[2]}. This combination suggests careers that "
        f"blend these three working styles."
    )