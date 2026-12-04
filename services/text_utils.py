"""Text normalisation helpers."""

import hashlib


def normalize(text: str | None) -> str:
    """Return text with leading/trailing whitespace stripped and runs collapsed."""
    if not text:
        return ""
    return " ".join(text.split())


def comment_key(text: str | None) -> str | None:
    """Return a SHA-256 hex key for normalized lowercase text, or None if blank."""
    cleaned = normalize(text)
    if not cleaned:
        return None
    return hashlib.sha256(cleaned.lower().encode("utf-8")).hexdigest()

