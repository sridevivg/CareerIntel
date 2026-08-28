# CareerIntel — AI-Powered Candidate Career Intelligence Platform

CareerIntel is an end-to-end candidate-focused career intelligence platform designed to empower job seekers through AI-driven resume optimization, deep semantic job match analysis, ATS compatibility screening, adaptive mock interviews, application pipeline tracking, and evidence-based rejection intelligence.

---

## 📋 Table of Contents

1. [Project Overview](#-project-overview)
2. [Problem Statement](#-problem-statement)
3. [Key Features](#-key-features)
4. [AI & Gemini Capabilities](#-ai--gemini-capabilities)
5. [Resume Analysis Workflow](#-resume-analysis-workflow)
6. [ATS Scoring System](#-ats-scoring-system)
7. [Evidence-Based Resume Improvements](#-evidence-based-resume-improvements)
8. [Job Requirement Extraction](#-job-requirement-extraction)
9. [Adaptive Mock Interview Engine](#-adaptive-mock-interview-engine)
10. [Rejection Intelligence & Roadmap](#-rejection-intelligence--roadmap)
11. [Application Pipeline Tracker](#-application-pipeline-tracker)
12. [Candidate Profile Management](#-candidate-profile-management)
13. [Authentication & Security](#-authentication--security)
14. [Technology Stack](#-technology-stack)
15. [Frontend Architecture](#-frontend-architecture)
16. [Backend Architecture](#-backend-architecture)
17. [AI Architecture](#-ai-architecture)
18. [API Structure](#-api-structure)
19. [Environment Variables](#-environment-variables)
20. [Local Development Setup](#-local-development-setup)
21. [Backend Setup](#-backend-setup)
22. [Frontend Setup](#-frontend-setup)
23. [Running the Application](#-running-the-application)
24. [Testing Instructions](#-testing-instructions)
25. [Production Build Instructions](#-production-build-instructions)
26. [Project Folder Structure](#-project-folder-structure)
27. [Error Handling & Reliability](#-error-handling--reliability)
28. [Security Considerations](#-security-considerations)
29. [Verification & Test Results](#-verification--test-results)
30. [Known Limitations](#-known-limitations)
31. [Future Improvements](#-future-improvements)

---

## 🎯 Project Overview

CareerIntel transforms job hunting from an opaque, trial-and-error process into an evidence-driven, intelligent career progression journey. Built strictly for job candidates, CareerIntel bridges the gap between candidate resumes and modern applicant tracking systems (ATS) using AI semantic reasoning.

---

## ⚠️ Problem Statement

Modern hiring processes rely heavily on Applicant Tracking Systems (ATS) and automated screening algorithms. Job seekers face several critical challenges:
- **Opacity**: Candidates receive generic rejection emails without actionable context regarding why their resume failed ATS screening.
- **Speculation vs Fact**: Generic advice confuses employer feedback with AI inferences.
- **Lack of Practice**: Technical and behavioral interviews are rarely aligned with target job descriptions.
- **Unsubstantiated Suggestions**: Existing resume tools invent achievements or hallucinate candidate experience.

CareerIntel solves these challenges by providing transparent ATS scoring, evidence-grounded resume rewrites, interactive mock interviews, and structured rejection intelligence.

---

## ✨ Key Features

- 🔐 **JWT Authentication & Protected Routes** — Secure user registration and login with token persistence.
- 📄 **Multi-Format Resume Upload & Parsing** — Supports PDF and DOCX parsing (< 10MB) with structured text extraction.
- 💼 **AI Job Requirement Extractor** — Parses raw job postings into required vs preferred skills, seniority levels, and responsibilities.
- 🎯 **Match & ATS Diagnostics** — Evaluates resume-to-JD fit and scores ATS structure, formatting, keywords, and job relevance.
- 🔍 **4-Tier Skill Gap Matrix** — Classifies skills into *Strong*, *Partial*, *Missing*, and *Critical* with actionable recommendations.
- ✏️ **Evidence-Based Bullet Improvements** — Rewrites resume achievements anchored strictly to verifiable candidate experience.
- 🎤 **Adaptive Mock Interview Simulator** — Contextual technical, behavioral, and mixed interview sessions with live evaluation reports.
- 📋 **5-Stage Application Kanban Board** — Tracks applications from *Applied*, *Under Review*, *Interview*, *Selected*, to *Rejected*.
- 🔎 **Rejection Intelligence & Actionable Roadmap** — Explicitly separates confirmed employer feedback from AI inferences and generates a checkable improvement checklist.
- 👤 **Candidate Profile Customization** — Manages target role preferences, experience levels, portfolios, and social links.

---

## 🧠 AI & Gemini Capabilities

CareerIntel integrates Google Gemini AI (`google-generativeai` v0.8.5 with `gemini-3.6-flash`) across five core intelligence workflows:
1. **Requirements Extractor**: Structuring raw job descriptions into actionable skill taxonomies.
2. **Semantic Match Engine**: Evaluating context alignment beyond simple keyword matching.
3. **Evidence-Grounded Resume Improver**: Rewriting resume bullets without hallucinating unverified experience.
4. **Adaptive Interviewer**: Generating contextual follow-up questions based on candidate answers.
5. **Rejection Intelligence**: Deducting skill, resume, and interview gaps from application feedback.

---

## 🔄 Resume Analysis Workflow

```text
[ Upload PDF/DOCX ]
        │
        ▼
[ Document Parser (PyMuPDF / python-docx) ]
        │
        ▼
[ Extract Raw Text & Candidate Profile ]
        │
        ▼
[ Compare Against Target Job Description ]
        │
        ▼
[ Compute Match Score, ATS Breakdown & Skill Matrix ]
```

---

## 📊 ATS Scoring System

The ATS compatibility diagnostic evaluates six core dimensions:
- **`job_relevance`**: Contextual alignment between resume content and target job duties.
- **`achievement_quality`**: Impact metrics and action-oriented bullet structures.
- **`keyword_optimization`**: Presence and density of target industry keywords.
- **`structure`**: Layout hierarchy, header parsing, and section organization.
- **`formatting`**: Clean typography, absence of non-parseable tables or graphics.
- **`section_completeness`**: Presence of essential resume sections (Summary, Experience, Skills, Education).

When no match analysis has been created, the Dashboard renders a subtle pastel **"Pending Analysis"** state instead of a fabricated score.

---

## ✏️ Evidence-Based Resume Improvements

Unlike naive AI tools that fabricate job titles or metric accomplishments, CareerIntel enforces strict evidence grounding:
- **`POST /api/resumes/{id}/improvements`**: Generates bullet suggestions anchored strictly to text extracted from the candidate's uploaded resume.
- **`PATCH /api/resumes/{id}/improvements/{iid}`**: Enables the candidate to **Accept**, **Edit** (with custom text), or **Reject** each suggestion.

---

## 💼 Job Requirement Extraction

When a candidate pastes a job description, `job_service.py` invokes Google Gemini to extract:
- **Required Skills**: Must-have technical and domain qualifications.
- **Preferred Skills**: Bonus or nice-to-have competencies.
- **Seniority Level**: Junior, Mid, Senior, Lead, or Executive.
- **Core Responsibilities**: Key daily deliverables expected in the role.

---

## 🎤 Adaptive Mock Interview Engine

The mock interview engine provides realistic candidate practice:
- **Custom Parameters**: Select technical, behavioral, or mixed focus with 5–20 questions.
- **`POST /api/interviews`**: Initializes the session and generates the first AI question.
- **`POST /api/interviews/{id}/answer`**: Evaluates candidate answers in real time for completeness, technical accuracy, and communication tone.
- **`GET /api/interviews/{id}/results`**: Delivers a final coaching report with score breakdown, strengths, weaknesses, and actionable recommendations.

---

## 🔎 Rejection Intelligence & Roadmap

When an application ends in rejection, CareerIntel turns disappointment into strategic growth:
- **Fact vs. Inference**:
  - **Confirmed Employer Notes**: Exact feedback provided by the hiring team (`confirmed_feedback`).
  - **AI Inferred Reasons**: Semantic analysis of resume and skill gaps (`ai_inferred_reasons`).
- **Interactive Roadmap**: Generates a prioritized, checkable action checklist (`high`, `medium`, `low`).
- **Endpoints**: `POST /api/feedback` and `GET /api/feedback/{id}` (No invalid list routes).

---

## 📋 Application Pipeline Tracker

Candidates track active job pursuits across 5 Kanban pipeline stages:
1. **Applied**
2. **Under Review**
3. **Interview**
4. **Selected**
5. **Rejected**

Changes persist instantly via `PUT /api/applications/{id}`.

---

## 👤 Candidate Profile Management

Candidates can manage their core professional identity via `Profile.tsx`:
- Full Name, Headline, and Career Bio
- Target Role & Years of Experience
- LinkedIn, GitHub, and Portfolio URLs
- API Endpoint: `PUT /api/profile`

---

## 🔐 Authentication & Security

- **JSON Web Tokens (JWT)**: Signed using `HS256` with configurable expiration (`ACCESS_TOKEN_EXPIRE_MINUTES`).
- **Password Security**: Hashed via `passlib` with `bcrypt`.
- **Protected Client Routes**: React `DashboardLayout` enforces token checks and redirects unauthenticated visits to `/`.

---

## 🛠️ Technology Stack

### Frontend
- **Framework**: React 19 + TypeScript + Vite
- **Styling**: Tailwind CSS v4 (Clean White + Soft Pastel SaaS Design System)
- **Icons**: Lucide React
- **Routing**: React Router v7
- **Linter**: Oxlint (`oxlint`)
- **Build Tool**: Vite + TypeScript compiler (`tsc -b`)

### Backend
- **Framework**: FastAPI (Python 3.9+)
- **ORM & Database**: SQLAlchemy v2 + PostgreSQL / SQLite
- **Validation**: Pydantic v2 + Pydantic Settings
- **Authentication**: JWT (HS256) with password hashing via passlib/bcrypt
- **Document Processing**: `PyMuPDF` (PDF) and `python-docx` (Word documents)

### AI & Language Models
- **Primary / Fallback Engine**: Multi-provider chain supporting OpenRouter (primary) and Google Gemini (fallback) via abstract `AIProvider` interface.
- **OpenRouter SDK/HTTP**: OpenAI-compatible REST API via `httpx` (`OPENROUTER_MODEL=meta-llama/llama-3.3-70b-instruct:free`).
- **Gemini SDK**: `google-generativeai` (v0.8.5 with `gemini-3.6-flash`).
- **Features**: Semantic matching, requirements extraction, resume bullet rewriting, adaptive interview questioning, rejection intelligence.

---

## 🏗️ Frontend Architecture

The frontend follows a modular component architecture:
- `src/components/`: Reusable UI primitives, gauges (`ScoreGauge.tsx`), navigation, and auth modal (`AuthModal.tsx`).
- `src/context/`: `AuthContext.tsx` managing global token state, current user payload, and modal triggers.
- `src/layouts/`: `PublicLayout` and protected `DashboardLayout`.
- `src/pages/`: Candidate views (`LandingPage`, `Dashboard`, `Resumes`, `Jobs`, `Analysis`, `Interviews`, `Applications`, `Feedback`, `Profile`).
- `src/services/api/client.ts`: Strongly-typed API client handling HTTP requests and auth header injection.

---

## 🏛️ Backend Architecture

The backend follows clean layered architecture:
- `app/core/`: Application settings, security utilities, database session factory, exception handlers.
- `app/models/`: SQLAlchemy database entities (`User`, `Resume`, `Job`, `ResumeAnalysis`, `Interview`, `Application`, `Feedback`).
- `app/schemas/`: Pydantic validation schemas for API inputs/outputs.
- `app/routers/`: FastAPI route controllers (`auth`, `users`, `resumes`, `jobs`, `analysis`, `interviews`, `applications`, `feedback`).
- `app/services/`: Business logic, document parsing, readiness scoring, and AI provider integrations.

---

## 🤖 AI Architecture & Multi-Provider Fallback

The AI layer is encapsulated in `app/ai/`:
- `provider.py`: Abstract `AIProvider` base interface & `get_ai_provider()` factory.
- `openrouter_provider.py`: Concrete `OpenRouterProvider` for OpenRouter models.
- `gemini_provider.py`: Concrete `GeminiProvider` for Google Gemini models.
- `fallback_provider.py`: Automatic `FallbackAIProvider` chain executing OpenRouter $\rightarrow$ Gemini fallback.
- `resume_analyzer.py`, `resume_improver.py`, `job_extractor.py`, `interview_service.py`: Domain-specific prompt generators and structured JSON parsers.

### Switching Providers & Configuration (`backend/.env`)
- `AI_PROVIDER=auto`: Automatic provider chain (OpenRouter primary with Gemini fallback).
- `AI_PROVIDER=openrouter`: Enforces OpenRouter model exclusively.
- `AI_PROVIDER=gemini`: Enforces Gemini model exclusively.

> 🔒 **Security Notice**: AI API keys (`OPENROUTER_API_KEY`, `GEMINI_API_KEY`) MUST remain strictly on the backend (`backend/.env`). Never expose AI keys in frontend `VITE_*` environment variables.

---

## 📡 API Structure

Definitive backend route mapping aligned with `API_CONTRACT.md`:

| Module | Method | Endpoint | Description |
|---|---|---|---|
| **Auth** | `POST` | `/api/auth/register` | Register candidate account |
| **Auth** | `POST` | `/api/auth/login` | Authenticate and obtain JWT |
| **Auth** | `GET` | `/api/auth/me` | Fetch authenticated user details |
| **Profile** | `GET` | `/api/profile` | Retrieve candidate profile |
| **Profile** | `PUT` | `/api/profile` | Update candidate profile |
| **Resumes** | `POST` | `/api/resumes/upload` | Upload PDF/DOCX resume file |
| **Resumes** | `GET` | `/api/resumes` | List candidate resumes |
| **Resumes** | `PUT` | `/api/resumes/{id}/default` | Set primary default resume |
| **Resumes** | `POST` | `/api/resumes/{id}/improvements` | Generate bullet improvements |
| **Resumes** | `PATCH` | `/api/resumes/{id}/improvements/{iid}` | Accept, Edit, or Reject suggestion |
| **Jobs** | `POST` | `/api/jobs` | Create job and extract requirements |
| **Jobs** | `GET` | `/api/jobs` | List saved target jobs |
| **Analysis** | `POST` | `/api/analysis` | Run match and ATS diagnostic |
| **Analysis** | `GET` | `/api/analysis/{id}/readiness` | Get career readiness composite score |
| **Interviews**| `POST` | `/api/interviews` | Initialize mock interview session |
| **Interviews**| `POST` | `/api/interviews/{id}/answer` | Submit answer for evaluation |
| **Interviews**| `GET` | `/api/interviews/{id}/results` | Fetch interview coaching report |
| **Apps** | `POST` | `/api/applications` | Create application tracker entry |
| **Apps** | `PUT` | `/api/applications/{id}` | Update application status or notes |
| **Feedback** | `POST` | `/api/feedback` | Generate rejection intelligence report |
| **Feedback** | `GET` | `/api/feedback/{id}` | Fetch feedback report by ID |

---

## ⚙️ Environment Variables

### Backend Configuration (`backend/.env`)
```ini
# Application Setup
APP_NAME="Resume Analyzer API"
APP_VERSION="1.0.0"
ENVIRONMENT="development"
DEBUG=True

# Database (PostgreSQL or SQLite)
DATABASE_URL=postgresql://username:password@localhost:5432/resume_analyzer

# JWT Authentication
JWT_SECRET_KEY=your_jwt_secret_key_here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080

# Google Gemini AI Provider (Backend ONLY - DO NOT EXPOSE TO FRONTEND)
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.6-flash

# File Storage
UPLOAD_DIR=uploads
MAX_UPLOAD_SIZE_MB=10

# CORS
CORS_ORIGINS=["http://localhost:3000","http://localhost:5173","http://localhost:5174","http://127.0.0.1:3000","http://127.0.0.1:5173","http://127.0.0.1:5174"]
```

### Frontend Configuration (`frontend/.env`)
```ini
# Frontend API Gateway Proxy URL
VITE_API_URL=http://localhost:8000
```

---

## 💻 Local Development Setup

### Prerequisites
- Python 3.9+
- Node.js 18+ and `npm`
- PostgreSQL 16 (or SQLite for local testing)
- Google Gemini API Key

---

### Backend Setup

```bash
# 1. Navigate to backend directory
cd backend

# 2. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# Edit .env with your DATABASE_URL and GEMINI_API_KEY

# 5. Run FastAPI dev server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be accessible at:
- **API Base**: `http://localhost:8000/api`
- **Health Check**: `http://localhost:8000/health`
- **Swagger Docs**: `http://localhost:8000/docs`

---

### Frontend Setup

```bash
# 1. Navigate to frontend directory
cd frontend

# 2. Install Node dependencies
npm install

# 3. Configure environment
cp .env.example .env

# 4. Start Vite development server
npm run dev
```

Frontend will be accessible at:
- **Web Application**: `http://localhost:5173`

---

## 🧪 Testing Instructions

### Backend Test Suite
```bash
cd backend
source venv/bin/activate
pytest -v
```
*Result: 25/25 passed across authentication, job parsing, ownership, and application lifecycle.*

---

## 📦 Production Build Instructions

```bash
cd frontend
npm run build
```
*Result: Strict TypeScript compilation and Vite build succeeded with 0 errors (`dist/` created).*

---

## 📂 Project Folder Structure

```text
Resume_analyzer/
├── API_CONTRACT.md              # Definitive REST API Contract
├── README.md                    # Project Documentation
│
├── backend/
│   ├── app/
│   │   ├── ai/                  # Gemini AI Provider & Prompts
│   │   ├── core/                # Security, Config & Exceptions
│   │   ├── database/            # SQLAlchemy Database Factory
│   │   ├── models/              # SQLAlchemy Database Entities
│   │   ├── routers/             # FastAPI Route Controllers
│   │   ├── schemas/             # Pydantic Request/Response Models
│   │   ├── services/            # Core Business Logic & AI Orchestrators
│   │   ├── tests/               # Pytest Integration Suite (25 Tests)
│   │   └── main.py              # Application Root & Middleware
│   ├── .env.example             # Backend Env Template
│   └── requirements.txt         # Backend Python Dependencies
│
└── frontend/
    ├── src/
    │   ├── components/          # Gauges, Primitives, Navigation, AuthModal
    │   ├── context/             # AuthContext & Session Management
    │   ├── layouts/             # Public & Protected Dashboard Layouts
    │   ├── pages/               # Candidate Views (8 Pages + Landing)
    │   ├── services/            # Typed API Client
    │   ├── types/               # TypeScript Contracts matching Pydantic
    │   ├── App.tsx              # Router Configuration
    │   └── main.tsx             # React DOM Root Entry
    ├── .env.example             # Frontend Env Template
    ├── package.json             # Frontend Dependencies & Scripts
    └── vite.config.ts           # Vite Proxy Configuration
```

---

## 🛡️ Error Handling & Reliability

CareerIntel implements sanitized, user-friendly exception handling for all Google Gemini API exceptions:
- **401 Unauthorized**: `"AI service authentication is not configured correctly."`
- **429 Rate Limit**: `"AI service usage limit reached. Please try again later."`
- **403 Forbidden**: `"AI service access is not permitted."`
- **500 / 503 Server Error**: `"AI service is temporarily unavailable."`

Raw backend stack traces and API keys are never exposed to the client.

---

## 🔒 Security Considerations

- **Secret Protection**: API keys and JWT signing secrets reside strictly in `backend/.env`.
- **Stateless Authentication**: JWT tokens are transmitted via standard `Authorization: Bearer <token>` HTTP headers.
- **ORM Parameterization**: All database queries utilize SQLAlchemy parameterization to prevent SQL injection vulnerabilities.
- **File Upload Protection**: Uploads are restricted to PDF and DOCX files ($\le$ 10MB) with filename sanitization.

---

## ✅ Verification & Test Results

```text
Backend Test Suite (pytest -v): 25 / 25 PASSED (100%)
Frontend Production Build (npm run build): 0 ERRORS (186ms build time)
Google Gemini AI Verification: LIVE GENERATION PASSED across all 5 AI workflows
API Contract Alignment: 100% compliant with API_CONTRACT.md
```

---

## 📌 Known Limitations

- **Free Tier Quotas**: Free-tier Google Gemini API keys may hit rate limits (HTTP 429) under rapid sequential requests.
- **Scanned PDFs**: Scanned image-only PDFs without OCR layers cannot have text extracted directly by PyMuPDF.

---

## 🔮 Future Improvements

- **OCR Integration**: Tesseract OCR for scanned PDF image extraction.
- **Live Voice Interview Simulator**: Real-time WebRTC audio practice for candidate mock interviews.
- **Automated Resume Tailoring Export**: Exporting optimized resumes directly to styled PDF and DOCX templates.
