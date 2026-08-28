"""
Fast deterministic resume parser — extracts structured sections from resume text
without requiring slow LLM network round-trips.
Produces structured data matching ParsedResumeData schema in < 5ms.
"""
import re
from typing import Any, Dict, List, Optional

# Section header patterns
SECTION_PATTERNS = {
    "summary": re.compile(
        r"^(?:professional\s+summary|executive\s+summary|summary|profile|about\s+me|objective)$",
        re.IGNORECASE,
    ),
    "skills": re.compile(
        r"^(?:skills|technical\s+skills|core\s+competencies|key\s+skills|skills\s*&\s*expertise|technologies|languages\s*&\s*databases|tools\s*&\s*technologies)$",
        re.IGNORECASE,
    ),
    "experience": re.compile(
        r"^(?:work\s+experience|experience|employment\s+history|professional\s+experience|career\s+history|internships?)$",
        re.IGNORECASE,
    ),
    "education": re.compile(
        r"^(?:education|academic\s+background|academics|qualifications|degrees?)$",
        re.IGNORECASE,
    ),
    "projects": re.compile(
        r"^(?:projects|personal\s+projects|academic\s+projects|key\s+projects|technical\s+projects)$",
        re.IGNORECASE,
    ),
    "certifications": re.compile(
        r"^(?:certifications?|certificates?|licenses?|courses\s*&\s*certifications?)$",
        re.IGNORECASE,
    ),
}

# Date/duration pattern: e.g. "2020 - 2024", "Jan 2021 – Present", "2023 – 2027"
DATE_PATTERN = re.compile(
    r"(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+)?\d{4}\s*(?:–|-|to)\s*(?:(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+)?\d{4}|present|current)",
    re.IGNORECASE,
)
YEAR_ONLY_PATTERN = re.compile(r"\b(19\d{2}|20\d{2})\b")


def parse_resume_fast(text: str, filename: Optional[str] = None) -> Dict[str, Any]:
    """
    Deterministically parses raw resume text into structured ParsedResumeData format.
    Executes in under 5 milliseconds.
    """
    if not text or not text.strip():
        return {
            "contact_info": {},
            "summary": "",
            "skills": [],
            "experience": [],
            "education": [],
            "projects": [],
            "certifications": [],
        }

    raw_lines = [l.strip() for l in text.splitlines()]
    lines = [l for l in raw_lines if l]

    contact_info = _extract_contact_info(lines, text)
    sections = _partition_sections(lines)

    summary = _parse_summary(sections.get("summary", []))
    skills = _parse_skills(sections.get("skills", []))
    experience = _parse_experience(sections.get("experience", []))
    education = _parse_education(sections.get("education", []))
    projects = _parse_projects(sections.get("projects", []))
    certifications = _parse_certifications(sections.get("certifications", []))

    # Fallback skills if not captured under a dedicated header
    if not skills and text:
        skills = _fallback_skill_extractor(text)

    return {
        "contact_info": contact_info,
        "summary": summary,
        "skills": skills,
        "experience": experience,
        "education": education,
        "projects": projects,
        "certifications": certifications,
    }


def _extract_contact_info(lines: List[str], full_text: str) -> Dict[str, str]:
    """Extract contact information: name, email, phone, links, location."""
    contact: Dict[str, str] = {}

    # 1. Email
    email_match = re.search(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", full_text)
    if email_match:
        contact["email"] = email_match.group(0).strip()

    # 2. Phone
    phone_match = re.search(
        r"(?:\+?\d{1,3}[\s\-.]?)?\(?\d{2,4}\)?[\s\-.]?\d{3,5}[\s\-.]?\d{4,5}", full_text
    )
    if phone_match:
        contact["phone"] = phone_match.group(0).strip()

    # 3. LinkedIn
    li_match = re.search(r"(?:https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+|linkedin\.com/in/[a-zA-Z0-9_-]+|linkedin:\s*[a-zA-Z0-9_-]+)", full_text, re.IGNORECASE)
    if li_match:
        contact["linkedin"] = li_match.group(0).strip()

    # 4. GitHub
    gh_match = re.search(r"(?:https?://(?:www\.)?github\.com/[a-zA-Z0-9_-]+|github\.com/[a-zA-Z0-9_-]+|github:\s*[a-zA-Z0-9_-]+)", full_text, re.IGNORECASE)
    if gh_match:
        contact["github"] = gh_match.group(0).strip()

    # 5. Name (usually line 0 or line 1)
    for line in lines[:3]:
        cleaned_line = re.sub(r"[§|#ïÐ•\(\)\+0-9]", "", line).strip()
        words = cleaned_line.split()
        if 1 <= len(words) <= 4 and "@" not in line and not _is_section_header(line):
            contact["name"] = cleaned_line
            break

    return contact


def _is_section_header(line: str) -> Optional[str]:
    """Check if a line matches any known section header."""
    clean = re.sub(r"[:\-_#*]", "", line).strip()
    if len(clean) > 40:
        return None
    for sec, pattern in SECTION_PATTERNS.items():
        if pattern.match(clean):
            return sec
    return None


def _partition_sections(lines: List[str]) -> Dict[str, List[str]]:
    """Partition lines into section buckets."""
    sections: Dict[str, List[str]] = {}
    current_sec = "header"

    for line in lines:
        matched_sec = _is_section_header(line)
        if matched_sec:
            current_sec = matched_sec
            if current_sec not in sections:
                sections[current_sec] = []
            continue

        if current_sec:
            sections.setdefault(current_sec, []).append(line)

    return sections


def _parse_summary(lines: List[str]) -> str:
    """Combine summary lines into a single paragraph."""
    return " ".join(lines).strip()


def _parse_skills(lines: List[str]) -> List[str]:
    """Parse skills by splitting on commas, bullets, and subcategory lines."""
    skills = []
    seen = set()
    category_headers = {
        "languages", "databases", "languages & databases", "frameworks",
        "ml & dl frameworks", "technologies", "tools & platforms", "tools",
        "libraries", "platforms", "devops", "cloud"
    }

    for line in lines:
        parts = re.split(r"[,;|•\t/]", line)
        for p in parts:
            item = p.strip()
            if ":" in item:
                item = item.split(":", 1)[1].strip()
            item = re.sub(r"^[•\-*]\s*", "", item).strip()
            if item and len(item) < 40 and item.lower() not in seen:
                if item.lower() not in category_headers and not _is_section_header(item):
                    seen.add(item.lower())
                    skills.append(item)

    return skills


def _parse_experience(lines: List[str]) -> List[Dict[str, Any]]:
    """Parse work experience into title, company, duration, responsibilities."""
    experiences: List[Dict[str, Any]] = []
    current_exp: Optional[Dict[str, Any]] = None

    for line in lines:
        is_bullet = bool(re.match(r"^[•\-*–\d+\.]\s*", line)) or line.startswith("–") or line.startswith("-")
        cleaned = re.sub(r"^[•\-*–\d+\.]\s*", "", line).strip()

        date_match = DATE_PATTERN.search(line)
        if date_match or (not is_bullet and len(cleaned.split()) <= 8 and not current_exp):
            if current_exp and (current_exp.get("title") or current_exp.get("company")):
                experiences.append(current_exp)

            duration = date_match.group(0) if date_match else ""
            title_part = line.replace(duration, "").strip(" |,-–")
            current_exp = {
                "title": title_part or "Role",
                "company": "",
                "duration": duration,
                "responsibilities": [],
            }
        elif current_exp:
            if is_bullet or len(cleaned) > 50:
                current_exp["responsibilities"].append(cleaned)
            elif not current_exp["company"]:
                current_exp["company"] = cleaned
            else:
                current_exp["responsibilities"].append(cleaned)

    if current_exp and (current_exp.get("title") or current_exp.get("company")):
        experiences.append(current_exp)

    return experiences


def _parse_education(lines: List[str]) -> List[Dict[str, Any]]:
    """Parse education entries: degree, institution, year."""
    education: List[Dict[str, Any]] = []
    current_edu: Optional[Dict[str, Any]] = None

    for line in lines:
        year_match = YEAR_ONLY_PATTERN.search(line)
        year_str = year_match.group(0) if year_match else ""

        is_degree = any(
            deg in line.lower()
            for deg in ["b.tech", "b.e", "b.s", "bachelor", "master", "m.s", "m.tech", "ph.d", "diploma", "secondary", "high school"]
        )

        if is_degree:
            if current_edu:
                education.append(current_edu)
            current_edu = {
                "degree": line.strip(),
                "institution": "",
                "year": year_str,
            }
        elif current_edu:
            if not current_edu["institution"] and not year_match and len(line) < 80:
                current_edu["institution"] = line.strip()
            elif year_str and not current_edu["year"]:
                current_edu["year"] = year_str

    if current_edu:
        education.append(current_edu)

    return education


def _parse_projects(lines: List[str]) -> List[Dict[str, Any]]:
    """Parse projects: name, description, technologies."""
    projects: List[Dict[str, Any]] = []
    current_proj: Optional[Dict[str, Any]] = None

    for line in lines:
        is_bullet = bool(re.match(r"^[•\-*–]\s*", line)) or line.startswith("•") or line.startswith("-")
        cleaned = re.sub(r"^[•\-*–]\s*", "", line).strip()

        # Project title: short line without bullet and not ending in period/comma
        if not is_bullet and 1 <= len(cleaned.split()) <= 7 and len(cleaned) < 60 and not cleaned.endswith((".", ",", ";")):
            if current_proj and current_proj.get("name"):
                projects.append(current_proj)
            current_proj = {
                "name": cleaned,
                "description": "",
                "technologies": [],
            }
        elif current_proj:
            if is_bullet or len(cleaned) > 20:
                if current_proj["description"]:
                    current_proj["description"] += " " + cleaned
                else:
                    current_proj["description"] = cleaned

    if current_proj and current_proj.get("name"):
        projects.append(current_proj)

    return projects


def _parse_certifications(lines: List[str]) -> List[str]:
    """Parse certifications list."""
    certs = []
    for line in lines:
        cleaned = re.sub(r"^[•\-*–\d+\.]\s*", "", line).strip()
        if cleaned and len(cleaned) < 100:
            certs.append(cleaned)
    return certs


def _fallback_skill_extractor(text: str) -> List[str]:
    """Common tech skills dictionary matching for unstructured resumes."""
    common_skills = [
        "Python", "Java", "C++", "C#", "JavaScript", "TypeScript", "React", "Node.js",
        "Next.js", "Vite", "FastAPI", "Django", "Flask", "PostgreSQL", "MySQL", "MongoDB",
        "Redis", "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Git", "TensorFlow",
        "PyTorch", "Scikit-Learn", "OpenCV", "Pandas", "NumPy", "NLP", "BERT", "LLM",
        "HTML", "CSS", "TailwindCSS", "REST API", "GraphQL", "CI/CD", "Linux"
    ]
    found = []
    lower_text = text.lower()
    for skill in common_skills:
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(pattern, lower_text):
            found.append(skill)
    return found
