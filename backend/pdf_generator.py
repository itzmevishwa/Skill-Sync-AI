"""
PDF report generator for Skill Sync AI — v2 (redesigned).

Uses ReportLab to produce a multi-page, properly-styled career report.
Fixes from v1:
- Bar chart now reflects actual scores (bug fix)
- Tables use Paragraph wrappers so long text wraps instead of clipping
- Modern color palette (indigo/violet/rose) instead of bland blue/gray
- Hero cover page with proper visual hierarchy
- Running header + page numbers on every content page
- Match score as a real visual progress bar
"""
from io import BytesIO
from datetime import datetime
from typing import List

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Table,
    TableStyle,
    Image,
    Flowable,
)
from reportlab.pdfgen import canvas

from backend.models import AssessmentResponse


# ============================================================
# DESIGN TOKENS — modern indigo/violet palette
# ============================================================
INDIGO = colors.HexColor("#4F46E5")       # primary
VIOLET = colors.HexColor("#7C3AED")       # accent
ROSE = colors.HexColor("#E11D48")         # alerts / gaps
EMERALD = colors.HexColor("#059669")      # strengths
AMBER = colors.HexColor("#D97706")        # medium priority

INK_900 = colors.HexColor("#0F172A")      # near-black for headings
INK_700 = colors.HexColor("#334155")      # body text
INK_500 = colors.HexColor("#64748B")      # muted
INK_300 = colors.HexColor("#CBD5E1")      # borders
INK_100 = colors.HexColor("#F1F5F9")      # subtle bg
INK_50 = colors.HexColor("#F8FAFC")       # lightest bg

# Page geometry
PAGE_W, PAGE_H = A4
CONTENT_W = PAGE_W - 4 * cm  # accounting for margins


# ============================================================
# CUSTOM FLOWABLES
# ============================================================

class HorizontalProgressBar(Flowable):
    """A real horizontal progress bar — not text-based."""

    def __init__(self, value: int, max_value: int = 100, width: float = 12 * cm,
                 height: float = 0.55 * cm, fill_color=INDIGO, bg_color=INK_100,
                 show_value: bool = True):
        super().__init__()
        self.value = max(0, min(max_value, value))
        self.max_value = max_value
        self.width = width
        self.height = height
        self.fill_color = fill_color
        self.bg_color = bg_color
        self.show_value = show_value

    def wrap(self, available_width, available_height):
        return self.width, self.height

    def draw(self):
        c = self.canv
        # Background track
        c.setFillColor(self.bg_color)
        c.roundRect(0, 0, self.width, self.height, 3, stroke=0, fill=1)

        # Filled portion
        fill_w = (self.value / self.max_value) * self.width
        if fill_w > 0:
            c.setFillColor(self.fill_color)
            c.roundRect(0, 0, fill_w, self.height, 3, stroke=0, fill=1)

        # Optional inline label
        if self.show_value:
            c.setFillColor(colors.white if fill_w > 30 else INK_700)
            c.setFont("Helvetica-Bold", 8)
            label = f"{self.value}/{self.max_value}"
            label_w = c.stringWidth(label, "Helvetica-Bold", 8)
            x = min(fill_w - label_w - 4, self.width - label_w - 4)
            x = max(x, 4)
            c.drawString(x, self.height / 2 - 3, label)


class CoverHero(Flowable):
    """The big colored hero block on the cover page."""

    def __init__(self, width: float, height: float, name: str, holland_code: str):
        super().__init__()
        self.width = width
        self.height = height
        self.name = name
        self.holland_code = holland_code

    def wrap(self, *args):
        return self.width, self.height

    def draw(self):
        c = self.canv
        # Indigo gradient effect (faked with two rectangles)
        c.setFillColor(INDIGO)
        c.roundRect(0, 0, self.width, self.height, 12, stroke=0, fill=1)

        # Diagonal accent band
        c.setFillColor(VIOLET)
        c.saveState()
        path = c.beginPath()
        path.moveTo(0, self.height * 0.6)
        path.lineTo(self.width, self.height * 0.85)
        path.lineTo(self.width, self.height)
        path.lineTo(0, self.height)
        path.close()
        c.clipPath(path, stroke=0, fill=0)
        c.roundRect(0, 0, self.width, self.height, 12, stroke=0, fill=1)
        c.restoreState()

        # Main title
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 38)
        c.drawString(1.5 * cm, self.height - 2.5 * cm, "Skill Sync AI")

        c.setFont("Helvetica", 14)
        c.setFillColor(colors.HexColor("#E0E7FF"))
        c.drawString(1.5 * cm, self.height - 3.3 * cm, "Personalized Career Assessment Report")

        # Holland Code badge (bottom right)
        c.setFillColor(colors.white)
        c.roundRect(self.width - 4.5 * cm, 1 * cm, 3.2 * cm, 1.7 * cm, 6, stroke=0, fill=1)
        c.setFillColor(INDIGO)
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(self.width - 2.9 * cm, 2.2 * cm, "HOLLAND CODE")
        c.setFont("Helvetica-Bold", 22)
        c.drawCentredString(self.width - 2.9 * cm, 1.3 * cm, self.holland_code)


class SectionBar(Flowable):
    """A short colored bar above section headings, like a tab marker."""

    def __init__(self, color=INDIGO, width: float = 1.2 * cm, height: float = 0.12 * cm):
        super().__init__()
        self.width = width
        self.height = height
        self.color = color

    def wrap(self, *a):
        return self.width, self.height

    def draw(self):
        c = self.canv
        c.setFillColor(self.color)
        c.roundRect(0, 0, self.width, self.height, 1, stroke=0, fill=1)


# ============================================================
# PARAGRAPH STYLES
# ============================================================

def _styles() -> dict:
    base = getSampleStyleSheet()
    return {
        "cover_name": ParagraphStyle(
            "CoverName", parent=base["Normal"],
            fontSize=20, textColor=INK_900, fontName="Helvetica-Bold",
            alignment=TA_LEFT, spaceAfter=4, leading=24,
        ),
        "cover_meta": ParagraphStyle(
            "CoverMeta", parent=base["Normal"],
            fontSize=10, textColor=INK_500, alignment=TA_LEFT, leading=14,
        ),
        "h1": ParagraphStyle(
            "H1", parent=base["Heading1"],
            fontSize=22, textColor=INK_900, fontName="Helvetica-Bold",
            spaceBefore=4, spaceAfter=4, leading=26,
        ),
        "h2": ParagraphStyle(
            "H2", parent=base["Heading2"],
            fontSize=14, textColor=INK_900, fontName="Helvetica-Bold",
            spaceBefore=10, spaceAfter=4, leading=18,
        ),
        "h3": ParagraphStyle(
            "H3", parent=base["Heading3"],
            fontSize=11, textColor=INDIGO, fontName="Helvetica-Bold",
            spaceBefore=8, spaceAfter=2, leading=14,
        ),
        "body": ParagraphStyle(
            "Body", parent=base["Normal"],
            fontSize=10, textColor=INK_700, alignment=TA_JUSTIFY,
            spaceAfter=5, leading=14,
        ),
        "body_tight": ParagraphStyle(
            "BodyTight", parent=base["Normal"],
            fontSize=9.5, textColor=INK_700, alignment=TA_LEFT,
            leading=13,
        ),
        "bullet": ParagraphStyle(
            "Bullet", parent=base["Normal"],
            fontSize=9.5, textColor=INK_700,
            leftIndent=12, bulletIndent=2, spaceAfter=2, leading=13,
        ),
        "small": ParagraphStyle(
            "Small", parent=base["Normal"],
            fontSize=8, textColor=INK_500, alignment=TA_CENTER, leading=10,
        ),
        "kicker": ParagraphStyle(
            "Kicker", parent=base["Normal"],
            fontSize=9, textColor=INDIGO, fontName="Helvetica-Bold",
            alignment=TA_LEFT, leading=11, spaceAfter=2,
        ),
        "th": ParagraphStyle(
            "TH", parent=base["Normal"],
            fontSize=9, textColor=colors.white, fontName="Helvetica-Bold",
            alignment=TA_LEFT, leading=11,
        ),
        "td": ParagraphStyle(
            "TD", parent=base["Normal"],
            fontSize=9, textColor=INK_700, alignment=TA_LEFT, leading=12,
        ),
        "td_strong": ParagraphStyle(
            "TDStrong", parent=base["Normal"],
            fontSize=9.5, textColor=INK_900, fontName="Helvetica-Bold",
            alignment=TA_LEFT, leading=12,
        ),
    }


# ============================================================
# RUNNING HEADER + PAGE NUMBERS
# ============================================================

def _page_decoration(canv: canvas.Canvas, doc, user_name: str):
    """Drawn on every page (except cover)."""
    canv.saveState()

    # Top header bar (thin)
    canv.setFillColor(INDIGO)
    canv.rect(0, PAGE_H - 0.4 * cm, PAGE_W, 0.4 * cm, stroke=0, fill=1)

    # Header text
    canv.setFont("Helvetica-Bold", 8.5)
    canv.setFillColor(INK_900)
    canv.drawString(2 * cm, PAGE_H - 1.1 * cm, "Skill Sync AI")
    canv.setFont("Helvetica", 8.5)
    canv.setFillColor(INK_500)
    canv.drawString(4.2 * cm, PAGE_H - 1.1 * cm, f"·  {user_name}")

    # Page number (right side)
    canv.setFont("Helvetica", 8.5)
    canv.setFillColor(INK_500)
    canv.drawRightString(PAGE_W - 2 * cm, PAGE_H - 1.1 * cm, f"Page {doc.page}")

    # Subtle divider under header
    canv.setStrokeColor(INK_300)
    canv.setLineWidth(0.3)
    canv.line(2 * cm, PAGE_H - 1.4 * cm, PAGE_W - 2 * cm, PAGE_H - 1.4 * cm)

    # Bottom footer
    canv.setFont("Helvetica", 7.5)
    canv.setFillColor(INK_500)
    canv.drawCentredString(PAGE_W / 2, 1 * cm,
                           "Powered by RIASEC psychometrics + Gemini AI")

    canv.restoreState()


# ============================================================
# HELPERS
# ============================================================

def _para_bullets(items: List[str], style, bullet: str = "•") -> List:
    return [Paragraph(f"{bullet}  {item}", style) for item in items]


def _riasec_chart(scores: dict, S: dict) -> List:
    """A proper visual RIASEC chart — each row is a real progress bar."""
    labels = [
        ("Realistic", "realistic", "Practical, hands-on"),
        ("Investigative", "investigative", "Analytical, scientific"),
        ("Artistic", "artistic", "Creative, expressive"),
        ("Social", "social", "Helping, teaching"),
        ("Enterprising", "enterprising", "Leadership, persuasion"),
        ("Conventional", "conventional", "Organized, methodical"),
    ]

    rows = []
    for name, key, desc in labels:
        score = scores.get(key, 0)
        bar = HorizontalProgressBar(score, 100, width=8.5 * cm, height=0.45 * cm,
                                    fill_color=INDIGO, bg_color=INK_100, show_value=True)
        rows.append([
            Paragraph(f"<b>{name}</b><br/><font size=7 color='#94A3B8'>{desc}</font>", S["td"]),
            bar,
        ])

    t = Table(rows, colWidths=[5 * cm, 9 * cm])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LINEBELOW", (0, 0), (-1, -2), 0.3, INK_100),
    ]))
    return [t]


def _match_score_bar(score: int) -> Flowable:
    """Visual match score bar for career headers."""
    return HorizontalProgressBar(
        score, 100,
        width=14 * cm, height=0.7 * cm,
        fill_color=EMERALD if score >= 80 else (AMBER if score >= 60 else ROSE),
        bg_color=INK_100,
        show_value=True,
    )


# ============================================================
# COVER PAGE
# ============================================================

def _build_cover(report: AssessmentResponse, S: dict) -> List:
    e = []
    e.append(Spacer(1, 0.5 * cm))

    # Hero block
    e.append(CoverHero(width=CONTENT_W, height=6.5 * cm,
                       name=report.user_name, holland_code=report.riasec_profile_code))

    e.append(Spacer(1, 1.5 * cm))

    # Name card
    e.append(Paragraph("PREPARED FOR", S["kicker"]))
    e.append(Paragraph(report.user_name, S["cover_name"]))
    e.append(Paragraph(f"Generated on {datetime.now().strftime('%d %B %Y')}", S["cover_meta"]))

    e.append(Spacer(1, 1.5 * cm))

    # Summary preview card
    summary_card = Table(
        [[
            Paragraph("<font color='#4F46E5'><b>YOUR PROFILE AT A GLANCE</b></font>", S["body_tight"]),
        ], [
            Paragraph(report.overall_summary, S["body"]),
        ]],
        colWidths=[CONTENT_W - 0.5 * cm],
    )
    summary_card.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), INK_50),
        ("BOX", (0, 0), (-1, -1), 0.5, INK_300),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("LINEBEFORE", (0, 0), (0, -1), 3, INDIGO),
    ]))
    e.append(summary_card)

    e.append(Spacer(1, 2 * cm))

    # Stat row (3 columns)
    e.append(_cover_stats(report, S))

    e.append(PageBreak())
    return e


def _cover_stats(report: AssessmentResponse, S: dict) -> Table:
    def stat(label, value, color):
        return Table([
            [Paragraph(f"<font color='{color.hexval()}'><b>{value}</b></font>",
                       ParagraphStyle("StatVal", fontSize=20, alignment=TA_CENTER,
                                      fontName="Helvetica-Bold"))],
            [Paragraph(f"<font color='#64748B' size='8'>{label}</font>",
                       ParagraphStyle("StatLbl", fontSize=8, alignment=TA_CENTER))],
        ], colWidths=[5 * cm])

    primary_score = report.primary_career.match_score
    secondary_score = report.secondary_career.match_score

    return Table(
        [[
            stat("PRIMARY MATCH", f"{primary_score}%", EMERALD),
            stat("SECONDARY MATCH", f"{secondary_score}%", INDIGO),
            stat("RECOMMENDATIONS", "2", VIOLET),
        ]],
        colWidths=[(CONTENT_W) / 3] * 3,
    )


# ============================================================
# RIASEC SECTION
# ============================================================

def _build_riasec_section(report: AssessmentResponse, riasec_scores: dict, S: dict) -> List:
    e = []
    e.append(SectionBar(color=INDIGO))
    e.append(Spacer(1, 0.2 * cm))
    e.append(Paragraph("Your RIASEC Profile", S["h1"]))
    e.append(Paragraph(
        f"Holland Code: <font color='#4F46E5'><b>{report.riasec_profile_code}</b></font>",
        S["body"],
    ))
    e.append(Spacer(1, 0.3 * cm))

    e.append(Paragraph(report.riasec_interpretation, S["body"]))
    e.append(Spacer(1, 0.5 * cm))

    e.append(Paragraph("Dimension Scores", S["h2"]))
    e.extend(_riasec_chart(riasec_scores, S))

    e.append(PageBreak())
    return e


# ============================================================
# CAREER SECTIONS
# ============================================================

def _career_header(career, label: str, S: dict) -> List:
    e = []
    e.append(SectionBar(color=EMERALD if label == "Primary" else VIOLET))
    e.append(Spacer(1, 0.2 * cm))

    badge_color = "#059669" if label == "Primary" else "#7C3AED"
    e.append(Paragraph(
        f"<font color='{badge_color}' size='10'><b>{label.upper()} CAREER</b></font>",
        S["kicker"],
    ))
    e.append(Paragraph(career.career_title, S["h1"]))
    e.append(Spacer(1, 0.3 * cm))

    # Match score bar
    e.append(Paragraph("MATCH SCORE", S["kicker"]))
    e.append(_match_score_bar(career.match_score))
    e.append(Spacer(1, 0.5 * cm))

    e.append(Paragraph("Why this fits you", S["h3"]))
    e.append(Paragraph(career.fit_reasoning, S["body"]))

    e.append(Paragraph("A day in the life", S["h3"]))
    e.append(Paragraph(career.day_in_the_life, S["body"]))

    return e


def _skills_table(career, S: dict) -> Table:
    """Three-column skills table — uses Paragraphs so text wraps."""
    cell_w = (CONTENT_W - 0.5 * cm) / 3

    header_cells = [
        Paragraph("<b>YOUR STRENGTHS</b>", S["th"]),
        Paragraph("<b>REQUIRED SKILLS</b>", S["th"]),
        Paragraph("<b>SKILL GAPS</b>", S["th"]),
    ]

    strengths = "<br/>".join(f"✓ {s}" for s in career.your_existing_strengths) or "—"
    required = "<br/>".join(f"• {s}" for s in career.required_skills) or "—"
    gaps = "<br/>".join(f"▲ {s}" for s in career.critical_skill_gaps) or "—"

    body_cells = [
        Paragraph(strengths, S["td"]),
        Paragraph(required, S["td"]),
        Paragraph(gaps, S["td"]),
    ]

    t = Table([header_cells, body_cells], colWidths=[cell_w] * 3)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), EMERALD),
        ("BACKGROUND", (1, 0), (1, 0), INDIGO),
        ("BACKGROUND", (2, 0), (2, 0), ROSE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ("TOPPADDING", (0, 1), (-1, 1), 12),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 12),
        ("BACKGROUND", (0, 1), (-1, 1), INK_50),
        ("BOX", (0, 0), (-1, -1), 0.5, INK_300),
        ("LINEAFTER", (0, 0), (0, -1), 0.5, INK_300),
        ("LINEAFTER", (1, 0), (1, -1), 0.5, INK_300),
    ]))
    return t


def _courses_table(career, S: dict) -> Table:
    """Course list with wrapped cells using Paragraphs."""
    rows = [[
        Paragraph("<b>PRIORITY</b>", S["th"]),
        Paragraph("<b>COURSE</b>", S["th"]),
        Paragraph("<b>PLATFORM</b>", S["th"]),
        Paragraph("<b>COST</b>", S["th"]),
    ]]

    for c in career.recommended_courses:
        priority_color = {
            "Must-do": "#E11D48",
            "Highly recommended": "#D97706",
            "Optional": "#059669",
        }.get(c.priority, "#64748B")

        rows.append([
            Paragraph(f"<font color='{priority_color}'><b>{c.priority}</b></font>", S["td"]),
            Paragraph(f"<b>{c.title}</b><br/><font size='8' color='#64748B'>{c.why_recommended}</font>", S["td"]),
            Paragraph(c.platform, S["td"]),
            Paragraph(f"<b>{c.cost_inr}</b><br/><font size='8' color='#64748B'>{c.duration}</font>", S["td"]),
        ])

    t = Table(rows, colWidths=[2.6 * cm, 7.4 * cm, 3 * cm, 3.5 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), INDIGO),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, INK_50]),
        ("BOX", (0, 0), (-1, -1), 0.5, INK_300),
        ("LINEBELOW", (0, 0), (-1, 0), 0, colors.white),
    ]))
    return t


def _salary_table(career, S: dict) -> Table:
    rows = [[
        Paragraph("<b>ENTRY-LEVEL</b>", S["th"]),
        Paragraph("<b>MID-LEVEL (3-5 YRS)</b>", S["th"]),
        Paragraph("<b>SENIOR (8+ YRS)</b>", S["th"]),
    ], [
        Paragraph(f"<font size='16'><b>{career.salary_range_inr.entry}</b></font>",
                  ParagraphStyle("SalCell", fontSize=14, alignment=TA_CENTER, textColor=INK_900)),
        Paragraph(f"<font size='16'><b>{career.salary_range_inr.mid}</b></font>",
                  ParagraphStyle("SalCell", fontSize=14, alignment=TA_CENTER, textColor=INK_900)),
        Paragraph(f"<font size='16'><b>{career.salary_range_inr.senior}</b></font>",
                  ParagraphStyle("SalCell", fontSize=14, alignment=TA_CENTER, textColor=INK_900)),
    ]]

    col_w = (CONTENT_W - 0.5 * cm) / 3
    t = Table(rows, colWidths=[col_w] * 3)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), INDIGO),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("BACKGROUND", (0, 1), (-1, 1), INK_50),
        ("BOX", (0, 0), (-1, -1), 0.5, INK_300),
        ("LINEAFTER", (0, 0), (0, -1), 0.5, INK_300),
        ("LINEAFTER", (1, 0), (1, -1), 0.5, INK_300),
    ]))
    return t


def _build_career_section(career, label: str, S: dict) -> List:
    e = []
    e.extend(_career_header(career, label, S))

    e.append(Spacer(1, 0.5 * cm))
    e.append(Paragraph("Skills Analysis", S["h2"]))
    e.append(Spacer(1, 0.2 * cm))
    e.append(_skills_table(career, S))

    e.append(PageBreak())

    # Courses page
    e.append(SectionBar(color=INDIGO))
    e.append(Spacer(1, 0.2 * cm))
    e.append(Paragraph(f"Learning Plan — {career.career_title}", S["h1"]))
    e.append(Spacer(1, 0.3 * cm))

    e.append(Paragraph("Recommended Courses", S["h2"]))
    e.append(_courses_table(career, S))
    e.append(Spacer(1, 0.4 * cm))

    if career.recommended_certifications:
        e.append(Paragraph("Worthwhile Certifications", S["h2"]))
        for cert in career.recommended_certifications:
            cert_card = Table(
                [[Paragraph(
                    f"<b>{cert.name}</b> <font color='#64748B'>— {cert.provider}</font><br/>"
                    f"<font size='8' color='#94A3B8'>Cost: {cert.estimated_cost_inr}</font><br/>"
                    f"<font size='9'>{cert.value_in_market}</font>",
                    S["body_tight"],
                )]],
                colWidths=[CONTENT_W - 0.5 * cm],
            )
            cert_card.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), INK_50),
                ("BOX", (0, 0), (-1, -1), 0.5, INK_300),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ("LINEBEFORE", (0, 0), (0, -1), 3, AMBER),
            ]))
            e.append(cert_card)
            e.append(Spacer(1, 0.2 * cm))

    e.append(PageBreak())

    # Roadmap page
    e.append(SectionBar(color=VIOLET))
    e.append(Spacer(1, 0.2 * cm))
    e.append(Paragraph(f"12-Month Roadmap — {career.career_title}", S["h1"]))
    e.append(Spacer(1, 0.4 * cm))

    for milestone in career.roadmap:
        milestone_box = Table(
            [[
                Paragraph(f"<b>{milestone.timeframe}</b>", S["h3"]),
            ]],
            colWidths=[CONTENT_W - 0.5 * cm],
        )
        milestone_box.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), INDIGO),
            ("LEFTPADDING", (0, 0), (-1, -1), 12),
            ("RIGHTPADDING", (0, 0), (-1, -1), 12),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
        ]))
        e.append(milestone_box)
        e.append(Spacer(1, 0.2 * cm))

        e.append(Paragraph("<b>Goals</b>", S["body_tight"]))
        e.extend(_para_bullets(milestone.goals, S["bullet"]))
        e.append(Spacer(1, 0.15 * cm))

        e.append(Paragraph("<b>Deliverables</b>", S["body_tight"]))
        e.extend(_para_bullets(milestone.deliverables, S["bullet"], bullet="◆"))
        e.append(Spacer(1, 0.4 * cm))

    e.append(PageBreak())

    # Compensation page
    e.append(SectionBar(color=EMERALD))
    e.append(Spacer(1, 0.2 * cm))
    e.append(Paragraph("Compensation & Market", S["h1"]))
    e.append(Spacer(1, 0.3 * cm))

    e.append(Paragraph("Salary Ranges in India", S["h2"]))
    e.append(_salary_table(career, S))
    e.append(Spacer(1, 0.6 * cm))

    e.append(Paragraph("Top Hiring Companies in India", S["h2"]))
    companies_text = "  •  ".join(f"<b>{c}</b>" for c in career.top_hiring_companies_india)
    e.append(Paragraph(companies_text, S["body"]))
    e.append(Spacer(1, 0.5 * cm))

    # Two-column outlook + challenges
    outlook_col = Table(
        [
            [Paragraph("<b>GROWTH OUTLOOK</b>", S["kicker"])],
            [Paragraph(career.career_growth_outlook, S["body"])],
        ],
        colWidths=[CONTENT_W / 2 - 0.3 * cm],
    )
    outlook_col.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), INK_50),
        ("LINEBEFORE", (0, 0), (0, -1), 3, EMERALD),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))

    challenges_inner = [Paragraph("<b>POTENTIAL CHALLENGES</b>", S["kicker"])]
    challenges_inner.extend(_para_bullets(career.potential_challenges, S["bullet"], bullet="▲"))
    challenges_col = Table([[c] for c in challenges_inner], colWidths=[CONTENT_W / 2 - 0.3 * cm])
    challenges_col.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), INK_50),
        ("LINEBEFORE", (0, 0), (0, -1), 3, ROSE),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (0, 0), 8),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))

    two_col = Table([[outlook_col, challenges_col]], colWidths=[CONTENT_W / 2, CONTENT_W / 2])
    two_col.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    e.append(two_col)

    e.append(PageBreak())
    return e


# ============================================================
# ACTION PLAN
# ============================================================

def _build_action_plan(report: AssessmentResponse, S: dict) -> List:
    e = []
    e.append(SectionBar(color=AMBER))
    e.append(Spacer(1, 0.2 * cm))
    e.append(Paragraph("Action Plan", S["h1"]))
    e.append(Paragraph(
        "Your personalized next steps — both immediate and strategic.",
        S["body"],
    ))
    e.append(Spacer(1, 0.5 * cm))

    # Quick wins card
    quick_inner = [Paragraph("<b>⚡ QUICK WINS — DO THIS WEEK</b>", S["kicker"])]
    quick_inner.extend(_para_bullets(report.quick_wins, S["bullet"]))
    quick_card = Table([[c] for c in quick_inner], colWidths=[CONTENT_W - 0.5 * cm])
    quick_card.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FEF3C7")),
        ("LINEBEFORE", (0, 0), (0, -1), 3, AMBER),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING", (0, 0), (0, 0), 12),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 12),
    ]))
    e.append(quick_card)
    e.append(Spacer(1, 0.5 * cm))

    # Long-term card
    long_card = Table(
        [
            [Paragraph("<b>🎯 LONG-TERM STRATEGIC ADVICE</b>", S["kicker"])],
            [Paragraph(report.long_term_advice, S["body"])],
        ],
        colWidths=[CONTENT_W - 0.5 * cm],
    )
    long_card.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EDE9FE")),
        ("LINEBEFORE", (0, 0), (0, -1), 3, VIOLET),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))
    e.append(long_card)

    e.append(Spacer(1, 1.5 * cm))

    # Footer signature
    e.append(Paragraph(
        f"<font color='#94A3B8' size='8'>Report ID: {report.user_name.replace(' ', '_')}-"
        f"{datetime.now().strftime('%Y%m%d%H%M')}</font>",
        S["small"],
    ))
    return e


# ============================================================
# MASTER FUNCTION
# ============================================================

def generate_pdf(report: AssessmentResponse, riasec_scores: dict) -> bytes:
    """Generate the complete redesigned PDF report. Returns PDF as bytes."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.6 * cm,
        title=f"Career Report — {report.user_name}",
        author="Skill Sync AI",
    )

    S = _styles()

    story = []
    story.extend(_build_cover(report, S))
    story.extend(_build_riasec_section(report, riasec_scores, S))
    story.extend(_build_career_section(report.primary_career, "Primary", S))
    story.extend(_build_career_section(report.secondary_career, "Secondary", S))
    story.extend(_build_action_plan(report, S))

    # Custom page decoration — header + footer on every non-cover page
    def on_later_pages(canv, doc_):
        if doc_.page > 1:
            _page_decoration(canv, doc_, report.user_name)

    doc.build(story, onFirstPage=lambda c, d: None, onLaterPages=on_later_pages)

    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes