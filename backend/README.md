# AI-Powered Resume Analyzer — Backend

A production-quality FastAPI backend for an AI-powered candidate career intelligence platform.

## Prerequisites

- Python 3.9+
- PostgreSQL 16 (Homebrew)
- Google Gemini API key (for AI features)

## Quick Start

### 1. Clone and navigate
```bash
cd backend/
```

### 2. Create virtual environment
```bash
python3 -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment
```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 5. Start PostgreSQL
```bash
pg_ctl -D /opt/homebrew/var/postgresql@16 start
# or: brew services start postgresql@16
```

### 6. Create the database
```bash
createdb resume_analyzer
```

### 7. Run the server
```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login and get JWT |
| GET | `/api/auth/me` | Get current user |

### Profile
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/profile` | Get profile |
| PUT | `/api/profile` | Update profile |

### Resumes
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/resumes/upload` | Upload PDF/DOCX |
| GET | `/api/resumes` | List resumes |
| GET | `/api/resumes/{id}` | Get resume |
| DELETE | `/api/resumes/{id}` | Delete resume |
| PUT | `/api/resumes/{id}/default` | Set as default |
| POST | `/api/resumes/{id}/improvements` | Generate AI improvements |
| PATCH | `/api/resumes/{id}/improvements/{iid}` | Accept/Edit/Reject suggestion |

### Jobs
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/jobs` | Create job description |
| GET | `/api/jobs` | List jobs |
| GET | `/api/jobs/{id}` | Get job |
| PUT | `/api/jobs/{id}` | Update job |
| DELETE | `/api/jobs/{id}` | Delete job |

### Analysis
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/analysis` | Run full analysis (resume + JD) |
| GET | `/api/analysis` | List analyses |
| GET | `/api/analysis/{id}` | Get analysis |
| GET | `/api/analysis/{id}/ats` | ATS analysis |
| GET | `/api/analysis/{id}/skills` | Skill gap analysis |
| GET | `/api/analysis/{id}/readiness` | Career readiness score |

### Interviews
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/interviews` | Create interview (returns first question) |
| GET | `/api/interviews` | List interviews |
| GET | `/api/interviews/{id}` | Get interview + current question |
| POST | `/api/interviews/{id}/answer` | Submit answer + get next question |
| GET | `/api/interviews/{id}/results` | Get complete evaluation |

### Applications
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/applications` | Track new application |
| GET | `/api/applications` | List applications |
| GET | `/api/applications/{id}` | Get application |
| PUT | `/api/applications/{id}` | Update status/notes |
| DELETE | `/api/applications/{id}` | Delete application |

### Feedback
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/feedback` | Generate rejection intelligence + roadmap |
| GET | `/api/feedback/{id}` | Get feedback |

## Running Tests
```bash
pytest app/tests/ -v --tb=short
```

## Project Structure
```
backend/
├── app/
│   ├── main.py           # FastAPI app factory
│   ├── core/             # Config, security, exceptions, dependencies
│   ├── database/         # SQLAlchemy setup
│   ├── models/           # ORM models (10 tables)
│   ├── schemas/          # Pydantic v2 schemas
│   ├── routers/          # Thin API routers
│   ├── services/         # Business logic layer
│   ├── ai/               # AI abstraction + Gemini provider
│   ├── utils/            # File, text, score utilities
│   └── tests/            # Pytest test suite
├── uploads/              # Resume file storage
├── .env                  # Secrets (gitignored)
├── .env.example          # Config template
└── requirements.txt
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | ✅ | PostgreSQL connection string |
| `JWT_SECRET_KEY` | ✅ | JWT signing secret (change in production!) |
| `GEMINI_API_KEY` | For AI features | Google Gemini API key |
| `GEMINI_MODEL` | No | Model name (default: gemini-1.5-flash) |
| `CORS_ORIGINS` | No | Allowed frontend origins |
| `UPLOAD_DIR` | No | File upload directory (default: uploads) |

## Security Notes

- All passwords are hashed with bcrypt — never stored in plain text
- JWT tokens expire after 7 days (configurable)
- Every resource is ownership-enforced — users cannot access each other's data
- Files are stored with UUID names to prevent path traversal
- Never commit `.env` to version control

## AI Transparency

- **Confirmed feedback ≠ AI inference** — Always clearly labeled
- **Career readiness ≠ hiring probability** — Readiness measures preparedness only
- **Resume improvement ≠ fabrication** — AI only improves existing content
- All AI scores are integers (0–100) — no misleading precision
