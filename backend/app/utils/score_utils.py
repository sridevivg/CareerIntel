"""
Score utilities — normalization, clamping, and classification helpers.
All scores are integers in the range 0–100.
"""
import math
from typing import Dict, List, Optional


def clamp_score(value: float, min_val: int = 0, max_val: int = 100) -> int:
    """Clamp a float to an integer in [min_val, max_val]."""
    return max(min_val, min(max_val, round(value)))


def average_scores(scores: List[Optional[float]], weights: Optional[List[float]] = None) -> int:
    """
    Compute weighted or simple average of a list of scores.
    None values are excluded from the calculation.
    Returns 0 if no valid scores.
    """
    valid = [(s, w) for s, w in zip(scores, weights or [1.0] * len(scores)) if s is not None]
    if not valid:
        return 0
    total_weight = sum(w for _, w in valid)
    if total_weight == 0:
        return 0
    weighted_sum = sum(s * w for s, w in valid)
    return clamp_score(weighted_sum / total_weight)


def readiness_label(score: int) -> str:
    """
    Map a readiness score to a human-readable label.
    NOTE: This is career readiness, NOT a hiring probability.
    """
    if score >= 85:
        return "Excellent"
    elif score >= 70:
        return "Good"
    elif score >= 50:
        return "Needs Improvement"
    else:
        return "Critical Gap"


def score_to_grade(score: int) -> str:
    """Convert a 0–100 score to a letter grade."""
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    else:
        return "F"


def normalize_percentage(value: float, total: float) -> int:
    """Convert a raw value/total to a 0–100 integer percentage."""
    if total <= 0:
        return 0
    return clamp_score((value / total) * 100)
