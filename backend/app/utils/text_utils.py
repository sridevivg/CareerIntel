"""
Text utilities — cleaning, chunking, and basic NLP helpers.
"""
import re
from typing import List


def clean_text(text: str) -> str:
    """Normalize whitespace and remove control characters."""
    if not text:
        return ""
    # Collapse whitespace
    text = re.sub(r"[ \t]+", " ", text)
    # Normalize line endings
    text = re.sub(r"\r\n|\r", "\n", text)
    # Remove consecutive blank lines (keep max 2)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def chunk_text(text: str, max_chars: int = 8000) -> List[str]:
    """
    Split text into chunks of at most max_chars characters.
    Tries to split on paragraph boundaries first, then sentences.
    """
    if len(text) <= max_chars:
        return [text]

    chunks = []
    paragraphs = text.split("\n\n")
    current = ""

    for para in paragraphs:
        if len(current) + len(para) + 2 <= max_chars:
            current = f"{current}\n\n{para}" if current else para
        else:
            if current:
                chunks.append(current.strip())
            # If single paragraph exceeds limit, split by sentence
            if len(para) > max_chars:
                sentences = re.split(r"(?<=[.!?])\s+", para)
                current = ""
                for sent in sentences:
                    if len(current) + len(sent) + 1 <= max_chars:
                        current = f"{current} {sent}" if current else sent
                    else:
                        if current:
                            chunks.append(current.strip())
                        current = sent
            else:
                current = para

    if current:
        chunks.append(current.strip())

    return chunks


def extract_email(text: str) -> str:
    """Extract first email address found in text."""
    match = re.search(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text)
    return match.group(0) if match else ""


def extract_phone(text: str) -> str:
    """Extract first phone number found in text."""
    match = re.search(
        r"(?:\+?\d{1,3}[\s\-.]?)?\(?\d{3}\)?[\s\-.]?\d{3}[\s\-.]?\d{4}", text
    )
    return match.group(0) if match else ""


def truncate(text: str, max_length: int = 500, suffix: str = "...") -> str:
    """Truncate text to max_length characters."""
    if not text or len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix
