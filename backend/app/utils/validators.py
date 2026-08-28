"""
Custom validators for common field types.
"""
import re
from typing import Optional


def validate_password_strength(password: str) -> Optional[str]:
    """
    Returns an error message string if password is weak, else None.
    Requirements: 8+ chars, at least one digit or special character.
    """
    if len(password) < 8:
        return "Password must be at least 8 characters long."
    if not re.search(r"[0-9!@#$%^&*(),.?\":{}|<>]", password):
        return "Password must contain at least one number or special character."
    return None


def validate_application_status(status: str) -> Optional[str]:
    """Validate application status value."""
    valid = {"Applied", "Under Review", "Interview", "Selected", "Rejected"}
    if status not in valid:
        return f"Invalid status. Must be one of: {', '.join(sorted(valid))}."
    return None


def validate_interview_type(interview_type: str) -> Optional[str]:
    valid = {"technical", "behavioral", "mixed"}
    if interview_type not in valid:
        return f"Invalid interview type. Must be one of: {', '.join(sorted(valid))}."
    return None
