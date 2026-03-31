"""
Response Formatters
===================
Formats raw graph data into structured, readable outputs
for the Streamlit UI.
"""

import pandas as pd
from models.schemas import QueryResult


def format_response(result: QueryResult) -> str:
    """
    Format a QueryResult into a user-friendly markdown string.

    Args:
        result: Structured query result from GraphRAG service.

    Returns:
        str: Formatted markdown response.
    """
    if not result or not result.formatted_answer:
        return "⚠️ No information found for your query."

    output = result.formatted_answer

    # Add confidence indicator
    confidence_emoji = _get_confidence_emoji(result.confidence)
    output += f"\n\n---\n{confidence_emoji} **Confidence:** {result.confidence:.0%}"

    if result.is_hallucination:
        output += (
            "\n\n⚠️ **Note:** This response may not be fully reliable. "
            "Please verify with a healthcare professional."
        )

    return output


def _get_confidence_emoji(confidence: float) -> str:
    """Map confidence score to an emoji indicator."""
    if confidence >= 0.8:
        return "🟢"
    elif confidence >= 0.6:
        return "🟡"
    else:
        return "🔴"


def format_interaction_table(interactions: list[dict]) -> pd.DataFrame:
    """
    Format drug interactions as a pandas DataFrame for Streamlit display.

    Args:
        interactions: List of interaction records from Neo4j.

    Returns:
        pd.DataFrame: Formatted interaction table.
    """
    if not interactions:
        return pd.DataFrame(columns=["Drug", "Severity", "Mechanism", "Recommendation"])

    rows = []
    for item in interactions:
        severity = item.get("severity") or item.get("interaction_severity", "Unknown")
        rows.append({
            "Drug": item.get("interacting_drug", "Unknown"),
            "Severity": severity,
            "Mechanism": item.get("mechanism", "N/A"),
            "Recommendation": item.get("recommendation", "N/A"),
        })

    df = pd.DataFrame(rows)
    return df


def format_side_effects_table(side_effects: list[dict]) -> pd.DataFrame:
    """
    Format side effects as a pandas DataFrame.

    Args:
        side_effects: List of side effect records from Neo4j.

    Returns:
        pd.DataFrame: Formatted side effects table.
    """
    if not side_effects:
        return pd.DataFrame(columns=["Side Effect", "Severity", "Frequency"])

    rows = []
    for item in side_effects:
        rows.append({
            "Side Effect": item.get("side_effect", "Unknown"),
            "Severity": item.get("severity", "Unknown"),
            "Frequency": item.get("frequency", "N/A"),
        })

    return pd.DataFrame(rows)
