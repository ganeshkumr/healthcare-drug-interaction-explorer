"""
LLM Provider — Free Tier via Groq
===================================
Uses Groq's free API with Llama 3.3 70B model.
Groq provides fast inference with generous free tier.

Get your free API key at: https://console.groq.com
"""

import logging
from langchain_groq import ChatGroq
from config import settings

logger = logging.getLogger(__name__)


def get_llm() -> ChatGroq:
    """
    Initialize the Groq LLM with Llama 3.3 70B model (free tier).

    Returns:
        ChatGroq: LangChain-compatible Groq LLM instance.

    Raises:
        ValueError: If GROQ_API_KEY is not configured.
    """
    if not settings.GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is not set. "
            "Get your free API key at https://console.groq.com "
            "and add it to your .env file."
        )

    llm = ChatGroq(
        model=settings.LLM_MODEL,
        temperature=settings.LLM_TEMPERATURE,
        api_key=settings.GROQ_API_KEY,
        max_tokens=2048,
    )

    logger.info(
        "LLM initialized: model=%s, temperature=%s",
        settings.LLM_MODEL,
        settings.LLM_TEMPERATURE,
    )
    return llm
