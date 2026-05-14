# 🎯 Skill Sync AI

> An AI-powered career assessment system that combines RIASEC psychometric science with Gemini LLM to generate personalized career recommendations, learning roadmaps, and PDF reports.

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.40-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Gemini](https://img.shields.io/badge/Gemini-2.5_Flash-4285F4?logo=google&logoColor=white)](https://ai.google.dev)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 🌟 What it does

Skill Sync AI is **not** a ChatGPT wrapper. It's a multi-layer system that:

1. **Collects structured user data** through a 6-section assessment (background, RIASEC psychometrics, skills inventory, interests, work values, constraints)
2. **Scores RIASEC dimensions** using a custom 18-question Holland Code engine — the same framework used by the US Department of Labor's O*NET system
3. **ML pre-filters careers** by mapping the user's 3-letter Holland Code to relevant career families before any LLM call
4. **Generates personalized recommendations** via Gemini 2.5 Flash with strict JSON-schema validation
5. **Produces a professional PDF report** with cover page, RIASEC chart, 12-month roadmap, and Indian salary data
6. **Persists every assessment** to SQLite for history view + re-export

---

## 📸 Screenshots

### Welcome Page (Light Mode)
![Welcome](docs/screenshots/welcome.png)

### RIASEC Assessment Quiz
![Quiz](docs/screenshots/quiz.png)

### Results Dashboard with Interactive Radar Chart
![Results Light](docs/screenshots/results-light.png)

### Dark Mode Toggle
![Results Dark](docs/screenshots/results-dark.png)

### Past Assessments History
![History](docs/screenshots/history.png)

### Generated PDF Report
![PDF Cover](docs/screenshots/pdf-cover.png)
![PDF Career](docs/screenshots/pdf-career.png)

---

## 🏗️ Architecture

```
┌──────────────────┐         ┌──────────────────┐
│   Streamlit UI   │ ◄─────► │  FastAPI Backend │
│   (8 pages)      │  HTTP   │   (7 endpoints)  │
└──────────────────┘         └────────┬─────────┘
                                      │
              ┌───────────────────────┼───────────────────────┐
              │                       │                       │
              ▼                       ▼                       ▼
      ┌──────────────┐       ┌──────────────────┐    ┌──────────────┐
      │   RIASEC     │       │    Gemini API    │    │   SQLite     │
      │   Engine     │       │ (Structured JSON)│    │ (SQLModel)   │
      │ + ML filter  │       └──────────────────┘    └──────────────┘
      └──────────────┘                                       │
                                                             ▼
                                                    ┌──────────────┐
                                                    │  ReportLab   │
                                                    │ PDF Generator│
                                                    └──────────────┘
```

### Why this architecture?

- **Pydantic schemas** at every boundary catch malformed LLM output before it reaches the UI
- **ML pre-filter** narrows Gemini's search space → more accurate, less hallucination
- **Structured JSON mode** on Gemini 2.5 Flash guarantees parseable output
- **SQLModel** unifies SQLAlchemy + Pydantic → less boilerplate
- **Separation of concerns** — `riasec.py`, `llm_service.py`, `pdf_generator.py` are independent modules

---

## 🛠️ Tech Stack

| Layer       | Technology                                |
|-------------|-------------------------------------------|
| Frontend    | Streamlit, Plotly, custom CSS theming     |
| Backend     | FastAPI, Uvicorn                          |
| LLM         | Google Gemini 2.5 Flash (free tier)       |
| Validation  | Pydantic v2                               |
| Database    | SQLite via SQLModel                       |
| ML          | scikit-learn (Holland Code → career map)  |
| PDF         | ReportLab                                 |
| Theming     | Light + Dark mode toggle                  |

---

## 🧠 The RIASEC Engine (the differentiator)

Most "AI career tools" just send vibes to ChatGPT. Skill Sync uses **Holland's RIASEC framework** (1959) — the gold-standard psychometric model behind real career counseling:

- **R**ealistic — practical, hands-on
- **I**nvestigative — analytical, scientific
- **A**rtistic — creative, expressive
- **S**ocial — helping, teaching
- **E**nterprising — leadership, persuasion
- **C**onventional — organized, methodical

18 questions → 6 dimension scores → 3-letter Holland Code → curated career families → grounded LLM prompt.

This is the layer that turns "AI guesses your career" into "scientifically-backed assessment, augmented by AI."

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11 or 3.12
- A free Gemini API key from [Google AI Studio](https://aistudio.google.com)

### Setup

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/skill-sync-ai.git
cd skill-sync-ai

# 2. Create a virtual environment
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file with your Gemini key
echo GEMINI_API_KEY=your_key_here > .env
```

### Run it

You'll need **two terminals**:

**Terminal 1 — Backend:**
```bash
uvicorn backend.main:app --port 8001
```

**Terminal 2 — Frontend:**
```bash
streamlit run frontend/app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser and start the assessment.

---

## 📂 Project Structure

```
skill-sync-ai/
├── backend/
│   ├── main.py               # FastAPI app + all endpoints
│   ├── models.py             # Pydantic models (input + output)
│   ├── schemas.py            # SQLModel DB tables
│   ├── database.py           # SQLite setup
│   ├── riasec.py             # RIASEC engine + Holland Code logic
│   ├── llm_service.py        # Gemini API wrapper + retries
│   ├── prompts.py            # LLM prompt templates
│   └── pdf_generator.py      # ReportLab PDF builder
├── frontend/
│   ├── app.py                # Welcome page
│   ├── shared.py             # Session state + CSS + helpers
│   └── pages/
│       ├── 1_👤_Profile.py
│       ├── 2_🧠_RIASEC_Quiz.py
│       ├── 3_🛠_Skills.py
│       ├── 4_💭_Interests.py
│       ├── 5_⚖️_Values.py
│       ├── 6_🎯_Constraints.py
│       ├── 7_📊_Results.py
│       └── 8_📜_History.py
├── data/
│   └── skill_sync.db         # SQLite database (auto-created)
├── .streamlit/
│   └── config.toml           # Streamlit theme config
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 🔌 API Endpoints

All endpoints are auto-documented at [http://localhost:8001/docs](http://localhost:8001/docs).

| Method | Endpoint                       | Purpose                                    |
|--------|--------------------------------|--------------------------------------------|
| GET    | `/`                            | Health + Gemini config check               |
| GET    | `/health`                      | Database connectivity check                |
| GET    | `/quiz/riasec-questions`       | Returns the 18 RIASEC questions            |
| POST   | `/quiz/score-riasec`           | Scores answers → Holland Code              |
| POST   | `/assessment/generate`         | Full LLM-generated career report           |
| POST   | `/assessment/pdf`              | PDF export of a report                     |
| GET    | `/assessment/history`          | List all past assessments                  |
| GET    | `/assessment/{id}`             | Fetch one past assessment by ID            |

---

## 🎯 Key Features

- ✅ **18-question RIASEC quiz** with Likert-scale scoring
- ✅ **Custom ML pre-filter** mapping 30+ Holland Code combinations to career families
- ✅ **Gemini structured JSON output** validated by Pydantic
- ✅ **Primary + Secondary career** recommendations with match scores
- ✅ **Course recommendations** mixing free (NPTEL, YouTube, Coursera audit) and paid (Udemy, upGrad) options
- ✅ **Indian-context grounded** — salary in INR LPA, real Indian employers
- ✅ **12-month roadmap** with milestone deliverables (GitHub projects, certifications)
- ✅ **PDF export** — 11-page professional report with cover, charts, tables
- ✅ **Past Assessments history** — persistent across sessions
- ✅ **Light + Dark theme** toggle
- ✅ **Interactive Plotly radar chart** for RIASEC visualization

---

## 🧩 Roadmap

- [ ] **RAG layer** — ground LLM responses in real O*NET career data
- [ ] **Evaluation framework** — LLM-as-judge to measure recommendation quality
- [ ] **Multi-user auth** — SSO via Google
- [ ] **Compare assessments** — side-by-side view of two past reports
- [ ] **Email delivery** — send PDF to user's inbox

---

## 📄 License

MIT — see [LICENSE](LICENSE) file.

---

## 👤 Author

**Vishwa A**

- LinkedIn: [(https://www.linkedin.com/in/vishwa444/)]
- Email: [vishwa.pvt.01@gmail.com]
- GitHub: [(https://github.com/itzmevishwa)]

---

*Built in 2026 · Powered by Gemini AI · Grounded in 70+ years of career psychology*
