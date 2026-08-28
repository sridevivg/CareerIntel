"""
FastAPI application factory.
Registers all routers, configures CORS, and sets up global exception handlers.
"""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.exceptions import AppException

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize resources on startup."""
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"AI features enabled: {settings.ai_enabled}")

    # Create uploads directory
    os.makedirs(settings.upload_dir, exist_ok=True)

    # Initialize database tables (safe — only creates missing tables)
    try:
        from app.database.init_db import init_db
        init_db()
    except Exception as e:
        logger.error(f"Database initialization error: {e}")

    yield
    logger.info("Shutting down...")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
## AI-Powered Resume Analyzer & Career Readiness Platform

A comprehensive backend API for candidate career intelligence.

### Features
- 🔐 **Authentication** — Secure JWT-based auth
- 📄 **Resume Management** — Upload, parse, and analyze PDF/DOCX resumes
- 💼 **Job Descriptions** — Save and analyze JDs with AI
- 🎯 **Match Analysis** — Compare resume against JD with detailed scoring
- 📊 **ATS Analysis** — Optimize for Applicant Tracking Systems
- 🔍 **Skill Gap Analysis** — Identify and classify skill gaps
- ✏️ **Resume Improvement** — Evidence-based suggestions only
- 🎤 **Adaptive Interviews** — Backend-controlled mock interviews
- 📈 **Career Readiness** — Composite readiness score (not hiring probability)
- 📋 **Application Tracking** — Full application lifecycle management
- 🔎 **Rejection Intelligence** — Confirmed feedback vs AI inference (clearly labeled)

### AI Transparency
AI-generated content is clearly distinguished from factual information.
Career readiness scores measure preparedness only — not hiring probability.
""",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Global Exception Handlers ──────────────────────────────────────────────────
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    detail = exc.detail if isinstance(exc.detail, dict) else {"message": str(exc.detail)}
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, **detail},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception on {request.url}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "An internal server error occurred.",
            "detail": "",
        },
    )


# ── Routers ───────────────────────────────────────────────────────────────────
from app.routers import auth, users, resumes, jobs, analysis, interviews, applications, feedback  # noqa: E402

API_PREFIX = "/api"

app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(users.router, prefix=API_PREFIX)
app.include_router(resumes.router, prefix=API_PREFIX)
app.include_router(jobs.router, prefix=API_PREFIX)
app.include_router(analysis.router, prefix=API_PREFIX)
app.include_router(interviews.router, prefix=API_PREFIX)
app.include_router(applications.router, prefix=API_PREFIX)
app.include_router(feedback.router, prefix=API_PREFIX)


# ── Health Check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "ai_enabled": settings.ai_enabled,
    }


@app.get("/", tags=["Health"])
def root():
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health",
    }
