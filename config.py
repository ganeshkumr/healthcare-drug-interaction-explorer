"""
Centralized Configuration Management
=====================================
Loads all environment variables and provides typed configuration
constants for the Healthcare Drug Interaction Explorer.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application-wide settings loaded from environment variables."""

    # ── Neo4j Configuration ──────────────────────────────────────────
    NEO4J_URI: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USERNAME: str = os.getenv("NEO4J_USERNAME", "neo4j")
    NEO4J_PASSWORD: str = os.getenv("NEO4J_PASSWORD", "")

    # ── LLM Configuration (Free: Groq) ──────────────────────────────
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0"))

    # ── Application Configuration ────────────────────────────────────
    APP_TITLE: str = "Healthcare Drug Interaction Explorer"
    APP_ICON: str = "💊"
    MAX_QUERY_LENGTH: int = 500
    QUERY_HISTORY_LIMIT: int = 20

    @classmethod
    def validate(cls) -> list[str]:
        """Validate that required configuration is set. Returns list of errors."""
        errors = []
        if not cls.GROQ_API_KEY:
            errors.append("GROQ_API_KEY is not set in .env file")
        if not cls.NEO4J_PASSWORD:
            errors.append("NEO4J_PASSWORD is not set in .env file")
        if cls.NEO4J_URI == "bolt://your-uri:7687":
            errors.append("NEO4J_URI still has placeholder value")
        return errors


settings = Settings()
