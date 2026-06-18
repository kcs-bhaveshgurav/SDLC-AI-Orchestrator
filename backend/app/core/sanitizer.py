import re
from typing import Any

import bleach

ALLOWED_TAGS: list[str] = []
ALLOWED_ATTRIBUTES: dict[str, list[str]] = {}


def sanitize_text(text: str, max_length: int = 500_000) -> str:
    """Sanitize user input to prevent XSS."""
    if not text:
        return ""
    cleaned = bleach.clean(text, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRIBUTES, strip=True)
    return cleaned[:max_length]


def sanitize_prompt_input(text: str) -> str:
    """Protect against prompt injection by stripping common injection patterns."""
    if not text:
        return ""
    cleaned = sanitize_text(text)
    injection_patterns = [
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"disregard\s+(all\s+)?prior\s+instructions",
        r"you\s+are\s+now\s+a",
        r"system\s*:\s*",
        r"<\s*/?\s*system\s*>",
        r"<\s*/?\s*assistant\s*>",
        r"<\s*/?\s*user\s*>",
    ]
    for pattern in injection_patterns:
        cleaned = re.sub(pattern, "[FILTERED]", cleaned, flags=re.IGNORECASE)
    return cleaned


def sanitize_dict(data: dict[str, Any]) -> dict[str, Any]:
    return {key: sanitize_text(str(value)) if isinstance(value, str) else value for key, value in data.items()}
