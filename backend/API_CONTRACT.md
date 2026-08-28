# API Contract

## Base URL

```text
http://localhost:8000/api
```

All API endpoints (except system health checks `/` and `/health`) are prefixed with `/api`.

---

## Authentication

Authentication is handled via JWT (JSON Web Tokens).

Include the JWT access token in the `Authorization` HTTP header for all protected endpoints:

```text
Authorization: Bearer <access_token>
```

- **Token Type**: `bearer`
- **Token Expiration**: 7 days (10,080 minutes)
- **Token Format**: Standard HS256 JWT containing user ID in `sub` claim.

---

## Common Error Format

### Application Errors (Custom Exception Handler)
When a business rule, ownership check, or resource error occurs, the server returns:

```json
{
  "success": false,
  "message": "Human readable error message",
  "detail": "Additional error details or resource ID"
}
```

### Request Validation Errors (FastAPI / Pydantic 422)
When incoming JSON fails schema validation:

```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    }
  ]
}
```

### Common HTTP Status Codes
| Status Code | Description | Meaning |
|---|---|---|
| `200 OK` | Success | Request succeeded |
| `201 Created` | Created | Resource successfully created |
| `204 No Content` | Deleted | Resource successfully deleted |
| `400 Bad Request` | Bad Request | Invalid input parameters |
| `401 Unauthorized` | Unauthorized | Missing or expired Bearer token |
| `403 Forbidden` | Forbidden | Authenticated user does not own the requested resource |
| `404 Not Found` | Not Found | Requested resource ID does not exist |
| `409 Conflict` | Conflict | Duplicate entry (e.g. email already registered) |
| `413 Too Large` | Entity Too Large | Uploaded file exceeds size limit (10 MB) |
| `415 Unsupported` | Media Type Error | Unsupported file type (Only PDF, DOCX allowed) |
| `422 Unprocessable` | Validation Error | Missing or invalid schema fields |
| `500 Server Error` | Internal Failure | Server-side runtime failure |
| `503 Service Error` | AI Unavailable | AI key missing or AI service error |

---

# 1. Authentication

### Base Path: `/api/auth`

---

## POST /api/auth/register

### Purpose
Register a new candidate user account and receive an access token.

### Authentication
Not required.

### Request Body
```json
{
  "full_name": "Jane Doe",
  "email": "jane@example.com",
  "password": "SecurePassword123!"
}
```

| Field | Type | Required | Validation | Description |
|---|---|---|---|---|
| `full_name` | string | Yes | 1–255 chars | Candidate's full name |
| `email` | string | Yes | Valid email format | Candidate's email address |
| `password` | string | Yes | 8–128 chars, min 1 digit/special char | Account password |

### Success Response (`201 Created`)
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "7e3c5127-18ac-4d00-8f08-ee778dad5193",
    "email": "jane@example.com",
    "full_name": "Jane Doe",
    "is_active": true,
    "headline": null,
    "bio": null,
    "location": null,
    "phone": null,
    "linkedin_url": null,
    "github_url": null,
    "portfolio_url": null,
    "target_role": null,
    "experience_years": null,
    "created_at": "2026-08-27T10:00:00Z",
    "updated_at": "2026-08-27T10:00:00Z"
  }
}
```

### Errors
- `409 Conflict`: Account with this email already exists.
- `422 Validation Error`: Missing required fields or weak password.

---

## POST /api/auth/login

### Purpose
Authenticate candidate credentials and return a Bearer access token.

### Authentication
Not required.

### Request Body
```json
{
  "email": "jane@example.com",
  "password": "SecurePassword123!"
}
```

### Success Response (`200 OK`)
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "7e3c5127-18ac-4d00-8f08-ee778dad5193",
    "email": "jane@example.com",
    "full_name": "Jane Doe",
    "is_active": true,
    "headline": null,
    "bio": null,
    "location": null,
    "phone": null,
    "linkedin_url": null,
    "github_url": null,
    "portfolio_url": null,
    "target_role": null,
    "experience_years": null,
    "created_at": "2026-08-27T10:00:00Z",
    "updated_at": "2026-08-27T10:00:00Z"
  }
}
```

### Errors
- `401 Unauthorized`: Invalid email or password.

---

## GET /api/auth/me

### Purpose
Fetch profile info for the currently authenticated user.

### Authentication
Required (`Authorization: Bearer <access_token>`).

### Success Response (`200 OK`)
```json
{
  "id": "7e3c5127-18ac-4d00-8f08-ee778dad5193",
  "email": "jane@example.com",
  "full_name": "Jane Doe",
  "is_active": true,
  "headline": "Senior Full-Stack Engineer",
  "bio": "Passionate developer...",
  "location": "San Francisco, CA",
  "phone": "+1-555-0199",
  "linkedin_url": "https://linkedin.com/in/janedoe",
  "github_url": "https://github.com/janedoe",
  "portfolio_url": "https://janedoe.dev",
  "target_role": "Lead Engineer",
  "experience_years": "5+",
  "created_at": "2026-08-27T10:00:00Z",
  "updated_at": "2026-08-27T10:00:00Z"
}
```

### Frontend Integration Notes
- Save `access_token` in local storage or auth context state.
- Attach `Authorization: Bearer <access_token>` to all protected API calls.

---

# 2. Profile

### Base Path: `/api/profile`

---

## GET /api/profile

### Purpose
Retrieve profile of the authenticated candidate.

### Authentication
Required.

### Success Response (`200 OK`)
Returns `UserPublic` object (same structure as `GET /api/auth/me`).

---

## PUT /api/profile

### Purpose
Update current user profile information. All fields are optional.

### Authentication
Required.

### Request Body
```json
{
  "full_name": "Jane Doe",
  "headline": "Senior Backend Engineer",
  "bio": "Specialized in Python and FastAPI.",
  "location": "San Francisco, CA",
  "phone": "+1-555-0199",
  "linkedin_url": "https://linkedin.com/in/janedoe",
  "github_url": "https://github.com/janedoe",
  "portfolio_url": "https://janedoe.dev",
  "target_role": "Backend Architect",
  "experience_years": "6+"
}
```

### Success Response (`200 OK`)
Returns updated `UserPublic` object.

---

# 3. Resumes

### Base Path: `/api/resumes`

---

## POST /api/resumes/upload

### Purpose
Upload a new resume document (PDF or DOCX). Text extraction and AI parsing trigger automatically.

### Authentication
Required.

### Content-Type
`multipart/form-data`

### Form Parameters
| Parameter | Type | Required | Description |
|---|---|---|---|
| `file` | File | Yes | PDF (`.pdf`) or DOCX (`.docx`) file (max 10MB) |

### Success Response (`201 Created`)
```json
{
  "id": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
  "user_id": "7e3c5127-18ac-4d00-8f08-ee778dad5193",
  "original_filename": "Jane_Doe_Resume.pdf",
  "file_type": "pdf",
  "file_size_bytes": 1048576,
  "title": null,
  "is_default": false,
  "parse_status": "done",
  "parsed_data": {
    "contact": {
      "name": "Jane Doe",
      "email": "jane@example.com",
      "phone": "+1-555-0199",
      "location": "San Francisco, CA",
      "linkedin": "linkedin.com/in/janedoe",
      "github": "github.com/janedoe",
      "portfolio": null
    },
    "summary": "Experienced Full-Stack Developer...",
    "skills": ["Python", "FastAPI", "React", "TypeScript", "PostgreSQL"],
    "experience": [
      {
        "title": "Senior Engineer",
        "company": "TechCorp",
        "duration": "2021 - Present",
        "location": "San Francisco, CA",
        "responsibilities": ["Led team of 5", "Built microservices"]
      }
    ],
    "projects": [],
    "education": [
      {
        "degree": "B.S. Computer Science",
        "institution": "Stanford University",
        "year": "2020",
        "gpa": "3.8"
      }
    ],
    "certifications": ["AWS Certified Developer"],
    "achievements": [],
    "languages": ["English"],
    "sections_present": ["contact", "summary", "skills", "experience", "education"]
  },
  "created_at": "2026-08-27T10:00:00Z",
  "updated_at": "2026-08-27T10:00:00Z"
}
```

### Errors
- `413 Payload Too Large`: Exceeds 10 MB limit.
- `415 Unsupported Media Type`: Not a PDF or DOCX file.
- `422 Unprocessable Entity`: Scanned PDF with no extractable text.

---

## GET /api/resumes

### Purpose
List all resumes owned by the authenticated candidate.

### Authentication
Required.

### Success Response (`200 OK`)
```json
[
  {
    "id": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
    "original_filename": "Jane_Doe_Resume.pdf",
    "file_type": "pdf",
    "file_size_bytes": 1048576,
    "title": "Primary Resume",
    "is_default": true,
    "parse_status": "done",
    "created_at": "2026-08-27T10:00:00Z"
  }
]
```

---

## GET /api/resumes/{resume_id}

### Purpose
Retrieve full details and parsed data of a specific resume.

### Authentication
Required (Ownership enforced).

### Success Response (`200 OK`)
Returns full `ResumeResponse` object.

### Errors
- `404 Not Found`: Resume ID does not exist.
- `403 Forbidden`: Resume belongs to another candidate.

---

## DELETE /api/resumes/{resume_id}

### Purpose
Delete a resume and remove its underlying file from storage.

### Authentication
Required (Ownership enforced).

### Success Response (`204 No Content`)

---

## PUT /api/resumes/{resume_id}/default

### Purpose
Set a specific resume as the user's primary/default resume. Unsets any previous default.

### Authentication
Required (Ownership enforced).

### Success Response (`200 OK`)
Returns updated `ResumeResponse` object with `"is_default": true`.

---

## POST /api/resumes/{resume_id}/improvements

### Purpose
Generate evidence-based AI improvement suggestions for a resume section.

### Authentication
Required (Ownership enforced).

### Query Parameters
| Parameter | Type | Required | Description |
|---|---|---|---|
| `job_id` | UUID string | No | Optional Job ID to target improvements toward a specific job |

### Success Response (`201 Created`)
```json
[
  {
    "id": "f8e7d6c5-b4a3-2109-8765-43210fedcba9",
    "resume_id": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
    "section": "experience",
    "original_text": "Built microservices for payment processing.",
    "suggested_text": "Architected and deployed 4 Python microservices handling over 50,000 daily payment transactions.",
    "reason": "Quantifies performance and adds strong action verbs.",
    "evidence": "Original resume mentions microservices and payment processing.",
    "improvement_type": "quantification",
    "status": "pending",
    "edited_text": null,
    "created_at": "2026-08-27T10:00:00Z",
    "updated_at": "2026-08-27T10:00:00Z"
  }
]
```

---

## PATCH /api/resumes/{resume_id}/improvements/{improvement_id}

### Purpose
Accept, edit, or reject a generated improvement suggestion.

### Authentication
Required (Ownership enforced).

### Request Body
```json
{
  "status": "accepted",
  "edited_text": null
}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `status` | string | Yes | `accepted` \| `edited` \| `rejected` |
| `edited_text` | string | No | Required if `status` is `edited` |

### Success Response (`200 OK`)
Returns updated `ImprovementResponse` object.

---

# 4. Jobs

### Base Path: `/api/jobs`

---

## POST /api/jobs

### Purpose
Create and save a job description. AI requirement extraction runs automatically.

### Authentication
Required.

### Request Body
```json
{
  "job_title": "Senior Python Developer",
  "company": "TechCorp",
  "description": "We are seeking a Senior Python Developer with FastAPI and PostgreSQL experience...",
  "location": "San Francisco, CA",
  "employment_type": "Full-time"
}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `job_title` | string | Yes | Job title (1–255 chars) |
| `company` | string | No | Company name |
| `description` | string | Yes | Full job description text (min 10 chars) |
| `location` | string | No | Location / Remote status |
| `employment_type` | string | No | Full-time, Contract, Part-time, etc. |

### Success Response (`201 Created`)
```json
{
  "id": "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e",
  "user_id": "7e3c5127-18ac-4d00-8f08-ee778dad5193",
  "job_title": "Senior Python Developer",
  "company": "TechCorp",
  "description": "We are seeking a Senior Python Developer with FastAPI...",
  "location": "San Francisco, CA",
  "employment_type": "Full-time",
  "parsed_requirements": {
    "required_skills": ["Python", "FastAPI", "PostgreSQL"],
    "preferred_skills": ["Docker", "Redis"],
    "technical_skills": ["Python", "FastAPI", "SQLAlchemy", "PostgreSQL"],
    "soft_skills": ["Leadership", "Communication"],
    "experience_requirements": ["5+ years experience"],
    "education_requirements": ["B.S. in Computer Science or equivalent"],
    "responsibilities": ["Design RESTful APIs", "Optimize queries"],
    "keywords": ["Python", "FastAPI", "Backend", "REST", "PostgreSQL"],
    "seniority_level": "senior",
    "domain": "Software Engineering"
  },
  "parse_status": "done",
  "created_at": "2026-08-27T10:00:00Z",
  "updated_at": "2026-08-27T10:00:00Z"
}
```

---

## GET /api/jobs

### Purpose
List all saved job descriptions for the authenticated candidate.

### Authentication
Required.

### Success Response (`200 OK`)
```json
[
  {
    "id": "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e",
    "job_title": "Senior Python Developer",
    "company": "TechCorp",
    "location": "San Francisco, CA",
    "parse_status": "done",
    "created_at": "2026-08-27T10:00:00Z"
  }
]
```

---

## GET /api/jobs/{job_id}

### Purpose
Get full details and parsed requirements of a specific job.

### Authentication
Required (Ownership enforced).

### Success Response (`200 OK`)
Returns full `JobResponse` object.

---

## PUT /api/jobs/{job_id}

### Purpose
Update a saved job description. Re-triggers AI parsing if description changes.

### Authentication
Required (Ownership enforced).

### Request Body
```json
{
  "job_title": "Lead Python Architect",
  "company": "TechCorp",
  "description": "Updated job description text...",
  "location": "Remote",
  "employment_type": "Full-time"
}
```

### Success Response (`200 OK`)
Returns updated `JobResponse` object.

---

## DELETE /api/jobs/{job_id}

### Purpose
Delete a saved job description.

### Authentication
Required (Ownership enforced).

### Success Response (`204 No Content`)

---

# 5. Analysis

### Base Path: `/api/analysis`

---

## POST /api/analysis

### Purpose
Run complete AI analysis between a selected resume and job description (Match analysis, ATS analysis, Skill Gaps, and Resume Health).

### Authentication
Required (Ownership enforced for both resume and job).

### Request Body
```json
{
  "resume_id": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
  "job_id": "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e"
}
```

### Success Response (`201 Created`)
```json
{
  "id": "c3d4e5f6-a7b8-9c0d-1e2f-3a4b5c6d7e8f",
  "user_id": "7e3c5127-18ac-4d00-8f08-ee778dad5193",
  "resume_id": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
  "job_id": "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e",
  "status": "done",
  "resume_health": {
    "overall_score": 88,
    "section_scores": {
      "contact": 100,
      "summary": 85,
      "skills": 90,
      "experience": 85,
      "projects": 80,
      "education": 95,
      "certifications": 90,
      "achievements": 75
    },
    "good_sections": ["contact", "education", "skills"],
    "weak_sections": ["achievements"],
    "missing_sections": [],
    "recommendations": ["Add quantified metrics to achievement bullets."]
  },
  "match": {
    "overall_score": 86,
    "skill_match": 88,
    "experience_match": 82,
    "project_relevance": 90,
    "education_match": 85,
    "keyword_coverage": 80,
    "semantic_similarity": 87,
    "skill_breakdown": [
      {
        "skill": "Python",
        "status": "strong",
        "importance": "high",
        "evidence": "Built machine learning projects using Python.",
        "recommendation": "Highlight Python project performance."
      },
      {
        "skill": "Docker",
        "status": "missing",
        "importance": "medium",
        "evidence": null,
        "recommendation": "Add Docker containerization experience if available."
      }
    ]
  },
  "ats": {
    "overall_score": 91,
    "keyword_optimization": 90,
    "structure": 95,
    "formatting": 92,
    "section_completeness": 88,
    "job_relevance": 91,
    "achievement_quality": 86,
    "working_well": ["Clear section headings", "Standard font structure"],
    "issues": ["Low keyword density for 'Microservices'"],
    "recommendations": ["Incorporate 'Microservices' in Experience section."]
  },
  "skill_gaps": [
    {
      "skill": "Docker",
      "status": "missing",
      "importance": "medium",
      "reason": "Required in JD but absent in resume.",
      "recommendation": "Learn Docker basics and list relevant deployment projects."
    }
  ],
  "created_at": "2026-08-27T10:00:00Z",
  "updated_at": "2026-08-27T10:00:00Z"
}
```

---

## GET /api/analysis

### Purpose
List all stored analyses for the candidate.

### Authentication
Required.

### Success Response (`200 OK`)
Returns array of `AnalysisResponse` objects.

---

## GET /api/analysis/{analysis_id}

### Purpose
Retrieve complete analysis results for a specific analysis ID.

### Authentication
Required (Ownership enforced).

### Success Response (`200 OK`)
Returns full `AnalysisResponse` object.

---

## GET /api/analysis/{analysis_id}/ats

### Purpose
Retrieve ATS specific scoring breakdown.

### Authentication
Required (Ownership enforced).

### Success Response (`200 OK`)
Returns `ATSScores` object.

---

## GET /api/analysis/{analysis_id}/skills

### Purpose
Retrieve Skill Gap analysis list.

### Authentication
Required (Ownership enforced).

### Success Response (`200 OK`)
Returns array of `SkillGapItem` objects.

---

## GET /api/analysis/{analysis_id}/readiness

### Purpose
Calculate candidate career readiness composite score (Resume + Match + Skill + Interview).

> **IMPORTANT**: This score measures candidate preparedness based on available evidence — it is **NOT** a hiring probability.

### Authentication
Required (Ownership enforced).

### Query Parameters
| Parameter | Type | Required | Description |
|---|---|---|---|
| `interview_id` | UUID string | No | Optional completed interview ID to include mock interview score |

### Success Response (`200 OK`)
```json
{
  "resume_score": 88,
  "match_score": 86,
  "skill_score": 88,
  "interview_score": 82,
  "overall_score": 86,
  "label": "Excellent"
}
```

| Label | Score Range | Meaning |
|---|---|---|
| `Excellent` | 85 – 100 | Fully prepared for target role |
| `Good` | 70 – 84 | Well prepared with minor gaps |
| `Needs Improvement` | 50 – 69 | Noticeable gaps in skills or experience |
| `Critical Gap` | 0 – 49 | Significant missing core requirements |

---

# 6. Interviews

### Base Path: `/api/interviews`

---

## POST /api/interviews

### Purpose
Create a new adaptive mock interview session and generate the **first question**.

> **CRITICAL**: The backend controls question sequencing based on job requirements and candidate profile. The frontend does NOT control question order.

### Authentication
Required.

### Request Body
```json
{
  "resume_id": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
  "job_id": "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e",
  "interview_type": "mixed",
  "total_questions": 10
}
```

| Field | Type | Required | Default | Allowed Values |
|---|---|---|---|---|
| `resume_id` | UUID string | No | null | Optional resume ID |
| `job_id` | UUID string | No | null | Optional target job ID |
| `interview_type` | string | No | `"mixed"` | `technical` \| `behavioral` \| `mixed` |
| `total_questions` | integer | No | `10` | Min 5, Max 20 |

### Success Response (`201 Created`)
```json
{
  "interview_id": "d4e5f6a7-b8c9-0d1e-2f3a-4b5c6d7e8f9a",
  "status": "in_progress",
  "interview_type": "mixed",
  "total_questions": 10,
  "first_question": {
    "question_id": "e5f6a7b8-c9d0-1e2f-3a4b-5c6d7e8f9a0b",
    "question": "Can you explain how you designed your microservice communication architecture in Python?",
    "question_number": 1,
    "category": "technical",
    "difficulty": "medium"
  }
}
```

---

## GET /api/interviews

### Purpose
List all mock interview sessions for the current candidate.

### Authentication
Required.

### Success Response (`200 OK`)
```json
[
  {
    "id": "d4e5f6a7-b8c9-0d1e-2f3a-4b5c6d7e8f9a",
    "interview_type": "mixed",
    "status": "in_progress",
    "overall_score": null,
    "total_questions": 10,
    "current_question_index": 1,
    "created_at": "2026-08-27T10:00:00Z"
  }
]
```

---

## GET /api/interviews/{interview_id}

### Purpose
Retrieve interview session state and current pending question.

### Authentication
Required (Ownership enforced).

### Success Response (`200 OK`)
```json
{
  "id": "d4e5f6a7-b8c9-0d1e-2f3a-4b5c6d7e8f9a",
  "status": "in_progress",
  "interview_type": "mixed",
  "total_questions": 10,
  "current_question_index": 1,
  "current_question": {
    "question_id": "e5f6a7b8-c9d0-1e2f-3a4b-5c6d7e8f9a0b",
    "question": "Can you explain how you designed your microservice communication architecture in Python?",
    "question_number": 1,
    "category": "technical",
    "difficulty": "medium"
  }
}
```

---

## POST /api/interviews/{interview_id}/answer

### Purpose
Submit candidate's answer for the current question. The backend evaluates the response, updates adaptive state, and returns the next question (or completion status).

### Authentication
Required (Ownership enforced).

### Request Body
```json
{
  "question_id": "e5f6a7b8-c9d0-1e2f-3a4b-5c6d7e8f9a0b",
  "answer": "We used asynchronous gRPC for internal service calls and Redis pub/sub for event broadcasting..."
}
```

### Success Response — Mid-Interview (`200 OK`)
```json
{
  "question_id": "f6a7b8c9-d0e1-2f3a-4b5c-6d7e8f9a0b1c",
  "question": "How did you handle database transactions and data consistency across microservices?",
  "question_number": 2,
  "total_estimate": 10,
  "category": "technical",
  "difficulty": "hard",
  "processing_status": "ready"
}
```

### Success Response — Final Answer Submitted (`200 OK`)
```json
{
  "status": "completed",
  "message": "Interview completed. Results are being processed."
}
```

---

## GET /api/interviews/{interview_id}/results

### Purpose
Retrieve complete post-interview evaluation, detailed question-level scores, strengths, weaknesses, and recommendations.

### Authentication
Required (Ownership enforced).

### Success Response (`200 OK`)
```json
{
  "id": "d4e5f6a7-b8c9-0d1e-2f3a-4b5c6d7e8f9a",
  "status": "completed",
  "overall_score": 84,
  "technical_score": 88,
  "problem_solving_score": 85,
  "communication_score": 80,
  "completeness_score": 82,
  "jd_relevance_score": 86,
  "strengths": [
    "Strong technical depth in gRPC and Redis architecture",
    "Clear problem-solving approach"
  ],
  "weaknesses": [
    "Could elaborate more on distributed tracing and monitoring"
  ],
  "recommendations": [
    "Review OpenTelemetry and Jaeger tracing patterns"
  ],
  "evaluation_summary": "Solid technical performance with clear domain knowledge in backend architecture.",
  "question_evaluations": [
    {
      "question_id": "e5f6a7b8-c9d0-1e2f-3a4b-5c6d7e8f9a0b",
      "question": "Can you explain how you designed your microservice communication architecture?",
      "candidate_answer": "We used asynchronous gRPC for internal service calls...",
      "score": 90,
      "strength": "Demonstrated deep knowledge of gRPC protocol and Redis pub/sub.",
      "weakness": "Did not mention load balancing strategies.",
      "recommendation": "Briefly mention envoy proxy or ingress controller setup."
    }
  ],
  "completed_at": "2026-08-27T10:15:00Z"
}
```

---

# 7. Applications

### Base Path: `/api/applications`

---

## POST /api/applications

### Purpose
Track a new job application.

### Authentication
Required.

### Request Body
```json
{
  "job_id": "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e",
  "company_name": "TechCorp",
  "job_title": "Senior Python Developer",
  "status": "Applied",
  "applied_date": "2026-08-27T10:00:00Z",
  "notes": "Applied via company portal",
  "source": "LinkedIn"
}
```

| Field | Type | Required | Default | Allowed Values |
|---|---|---|---|---|
| `job_id` | UUID string | No | null | Optional linked job ID |
| `company_name` | string | No | null | Company name |
| `job_title` | string | No | null | Applied job title |
| `status` | string | No | `"Applied"` | `Applied` \| `Under Review` \| `Interview` \| `Selected` \| `Rejected` |
| `applied_date` | datetime string | No | current time | Application date |
| `notes` | string | No | null | Custom candidate notes |
| `source` | string | No | null | Application source (LinkedIn, Referral, etc.) |

### Success Response (`201 Created`)
```json
{
  "id": "e5f6a7b8-c9d0-1e2f-3a4b-5c6d7e8f9a0b",
  "user_id": "7e3c5127-18ac-4d00-8f08-ee778dad5193",
  "job_id": "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e",
  "company_name": "TechCorp",
  "job_title": "Senior Python Developer",
  "status": "Applied",
  "applied_date": "2026-08-27T10:00:00Z",
  "notes": "Applied via company portal",
  "source": "LinkedIn",
  "created_at": "2026-08-27T10:00:00Z",
  "updated_at": "2026-08-27T10:00:00Z"
}
```

---

## GET /api/applications

### Purpose
List all job applications tracked by the candidate.

### Authentication
Required.

### Success Response (`200 OK`)
Returns array of `ApplicationResponse` objects.

---

## GET /api/applications/{application_id}

### Purpose
Get details of a single tracked application.

### Authentication
Required (Ownership enforced).

### Success Response (`200 OK`)
Returns full `ApplicationResponse` object.

---

## PUT /api/applications/{application_id}

### Purpose
Update status, notes, or source of a tracked application.

### Authentication
Required (Ownership enforced).

### Request Body
```json
{
  "status": "Interview",
  "notes": "First round scheduled for Monday",
  "source": "LinkedIn"
}
```

### Success Response (`200 OK`)
Returns updated `ApplicationResponse` object.

---

## DELETE /api/applications/{application_id}

### Purpose
Delete an application record.

### Authentication
Required (Ownership enforced).

### Success Response (`204 No Content`)

---

# 8. Feedback

### Base Path: `/api/feedback`

---

## POST /api/feedback

### Purpose
Generate rejection intelligence and personalized improvement roadmap.

> **CRITICAL RULE**: The backend strictly separates **Confirmed Employer Feedback** (supplied by employer) from **AI Inferred Reasons** (AI generated). AI inference is NEVER presented as confirmed employer feedback.

### Authentication
Required.

### Request Body
```json
{
  "application_id": "e5f6a7b8-c9d0-1e2f-3a4b-5c6d7e8f9a0b",
  "analysis_id": "c3d4e5f6-a7b8-9c0d-1e2f-3a4b5c6d7e8f",
  "confirmed_feedback_text": "Selected candidate with more Kubernetes production experience."
}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `application_id` | UUID string | No | Linked application ID |
| `analysis_id` | UUID string | No | Linked analysis ID |
| `confirmed_feedback_text` | string | No | Actual text received from employer (if any) |

### Success Response (`201 Created`)
```json
{
  "id": "f6a7b8c9-d0e1-2f3a-4b5c-6d7e8f9a0b1c",
  "user_id": "7e3c5127-18ac-4d00-8f08-ee778dad5193",
  "application_id": "e5f6a7b8-c9d0-1e2f-3a4b-5c6d7e8f9a0b",
  "analysis_id": "c3d4e5f6-a7b8-9c0d-1e2f-3a4b5c6d7e8f",
  "confirmed_feedback": "Selected candidate with more Kubernetes production experience.",
  "ai_inferred_reasons": [
    "Resume lacked explicit Kubernetes cluster management experience (AI Inference)",
    "Candidate demonstrated partial skill match in cloud DevOps tooling (AI Inference)"
  ],
  "skill_gap_issues": ["Kubernetes", "AWS EKS"],
  "resume_issues": ["DevOps section lacked production metric evidence"],
  "interview_issues": ["Could improve answer depth on container orchestration"],
  "roadmap": [
    {
      "title": "Learn Kubernetes Production Deployment",
      "description": "Complete hands-on container orchestration project using EKS/Minikube.",
      "priority": "high",
      "reason": "Crucial requirement mentioned in target job description.",
      "recommended_action": "Deploy a multi-container FastAPI app to Kubernetes.",
      "is_completed": false
    }
  ],
  "created_at": "2026-08-27T10:00:00Z",
  "updated_at": "2026-08-27T10:00:00Z"
}
```

---

## GET /api/feedback/{feedback_id}

### Purpose
Retrieve feedback and improvement roadmap details.

### Authentication
Required (Ownership enforced).

### Success Response (`200 OK`)
Returns `FeedbackResponse` object.

---

# Complete Endpoint Index

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| `POST` | `/api/auth/register` | No | Register new candidate account |
| `POST` | `/api/auth/login` | No | Authenticate and obtain JWT access token |
| `GET` | `/api/auth/me` | Yes | Get authenticated user profile |
| `GET` | `/api/profile` | Yes | Get profile information |
| `PUT` | `/api/profile` | Yes | Update profile information |
| `POST` | `/api/resumes/upload` | Yes | Upload PDF/DOCX resume file |
| `GET` | `/api/resumes` | Yes | List candidate's uploaded resumes |
| `GET` | `/api/resumes/{resume_id}` | Yes | Get resume details & parsed data |
| `DELETE` | `/api/resumes/{resume_id}` | Yes | Delete resume and stored file |
| `PUT` | `/api/resumes/{resume_id}/default` | Yes | Set resume as primary default |
| `POST` | `/api/resumes/{resume_id}/improvements` | Yes | Generate AI improvement suggestions |
| `PATCH` | `/api/resumes/{resume_id}/improvements/{improvement_id}` | Yes | Accept/Edit/Reject improvement suggestion |
| `POST` | `/api/jobs` | Yes | Create & parse job description |
| `GET` | `/api/jobs` | Yes | List saved job descriptions |
| `GET` | `/api/jobs/{job_id}` | Yes | Get job description details & requirements |
| `PUT` | `/api/jobs/{job_id}` | Yes | Update job description |
| `DELETE` | `/api/jobs/{job_id}` | Yes | Delete job description |
| `POST` | `/api/analysis` | Yes | Run complete AI analysis (Match, ATS, Skills, Health) |
| `GET` | `/api/analysis` | Yes | List candidate's analyses |
| `GET` | `/api/analysis/{analysis_id}` | Yes | Get complete analysis details |
| `GET` | `/api/analysis/{analysis_id}/ats` | Yes | Get ATS scoring breakdown |
| `GET` | `/api/analysis/{analysis_id}/skills` | Yes | Get Skill Gap items |
| `GET` | `/api/analysis/{analysis_id}/readiness` | Yes | Calculate Career Readiness composite score |
| `POST` | `/api/interviews` | Yes | Create adaptive interview (returns 1st question) |
| `GET` | `/api/interviews` | Yes | List candidate's interviews |
| `GET` | `/api/interviews/{interview_id}` | Yes | Get interview state & current question |
| `POST` | `/api/interviews/{interview_id}/answer` | Yes | Submit answer & receive next question |
| `GET` | `/api/interviews/{interview_id}/results` | Yes | Get post-interview evaluation & scores |
| `POST` | `/api/applications` | Yes | Track job application |
| `GET` | `/api/applications` | Yes | List tracked applications |
| `GET` | `/api/applications/{application_id}` | Yes | Get application details |
| `PUT` | `/api/applications/{application_id}` | Yes | Update application status/notes |
| `DELETE` | `/api/applications/{application_id}` | Yes | Delete application record |
| `POST` | `/api/feedback` | Yes | Generate rejection intelligence & roadmap |
| `GET` | `/api/feedback/{feedback_id}` | Yes | Get feedback & roadmap details |

---

# Frontend Integration Gaps

No known frontend integration gaps found. Every required candidate journey feature (Auth, Profile, Resume Upload/Parsing/Improvement, Job Parsing, Resume/JD Match, ATS Analysis, Skill Gap, Mock Interview Flow, Application Tracking, Rejection Intelligence, and Roadmap) is backed by dedicated, tested FastAPI endpoints.
