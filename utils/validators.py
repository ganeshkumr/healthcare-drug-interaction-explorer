"""
Input Validators
================
Sanitizes and validates user input to prevent
injection attacks and ensure query quality.
"""

import re
from config import settings


def sanitize_input(text: str) -> str:
    """
    Sanitize user input to prevent Cypher injection.

    Args:
        text: Raw user input string.

    Returns:
        str: Sanitized input string.
    """
    if not text:
        return ""

    # Remove potentially dangerous Cypher characters
    # but keep medical punctuation (hyphens, periods, etc.)
    sanitized = text.strip()

    # Remove common injection patterns
    dangerous_patterns = [
        r'[;\{\}]',           # Cypher statement terminators and blocks
        r'(MERGE|CREATE|DELETE|DROP|SET|REMOVE)\s',  # Write operations
        r'(CALL|YIELD)',       # Procedure calls
    ]

    for pattern in dangerous_patterns:
        sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE)

    # Limit length
    sanitized = sanitized[:settings.MAX_QUERY_LENGTH]

    return sanitized


def validate_query(query: str) -> tuple[bool, str]:
    """
    Validate a user query for quality and safety.

    Args:
        query: The user's input query.

    Returns:
        tuple: (is_valid, error_message)
    """
    if not query or not query.strip():
        return False, "Please enter a query."

    if len(query.strip()) < 3:
        return False, "Query is too short. Please be more specific."

    if len(query) > settings.MAX_QUERY_LENGTH:
        return False, f"Query is too long (max {settings.MAX_QUERY_LENGTH} characters)."

    # Check for meaningful medical content
    medical_keywords = {
        "drug", "medication", "medicine", "treat", "condition",
        "interact", "side effect", "symptom", "cause", "disease",
        "patient", "dose", "risk", "what", "how", "which", "does",
        "can", "list", "show", "find", "between",
    }

    query_words = set(query.lower().split())
    if not query_words & medical_keywords:
        # Still allow the query, but warn
        return True, ""

    return True, ""
