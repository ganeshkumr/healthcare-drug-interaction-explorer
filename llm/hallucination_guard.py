"""
Hallucination Guard
===================
Validates LLM outputs against the graph schema and query results
to detect and flag potential hallucinations.

This is a critical component for medical applications where
accuracy is paramount.
"""

import logging
import re

logger = logging.getLogger(__name__)

# Known valid labels and relationship types in our graph
VALID_LABELS = {"Drug", "Condition", "SideEffect"}
VALID_RELATIONSHIPS = {"TREATS", "INTERACTS_WITH", "CAUSES"}
VALID_PROPERTIES = {
    "name", "category", "description", "severity", "mechanism",
    "recommendation", "evidence", "frequency",
}


class HallucinationGuard:
    """
    Detects potential hallucinations in Cypher queries and LLM responses.

    Checks performed:
    1. Schema Validation — ensures Cypher uses only known labels/relationships
    2. Empty Result Detection — flags when graph returns no data
    3. Confidence Scoring — estimates answer reliability
    """

    def __init__(self, graph):
        self.graph = graph
        self._drug_names: set[str] = set()
        self._condition_names: set[str] = set()
        self._refresh_cached_names()

    def _refresh_cached_names(self) -> None:
        """Cache known entity names from the graph for validation."""
        try:
            drugs = self.graph.query("MATCH (d:Drug) RETURN d.name AS name")
            self._drug_names = {r["name"].lower() for r in drugs if r.get("name")}

            conditions = self.graph.query(
                "MATCH (c:Condition) RETURN c.name AS name"
            )
            self._condition_names = {
                r["name"].lower() for r in conditions if r.get("name")
            }
        except Exception as e:
            logger.warning("Failed to refresh cached names: %s", str(e))

    def validate_cypher(self, cypher: str) -> dict:
        """
        Validate a generated Cypher query against the known schema.

        Args:
            cypher: The generated Cypher query string.

        Returns:
            dict: Validation result with 'is_valid', 'issues', and 'risk_level'.
        """
        issues = []
        cypher_upper = cypher.upper()

        # Check for destructive operations
        destructive_ops = ["DELETE", "REMOVE", "DROP", "CREATE INDEX", "SET "]
        for op in destructive_ops:
            if op in cypher_upper:
                issues.append(f"Destructive operation detected: {op}")

        # Check for unknown labels using regex
        label_pattern = re.findall(r':(\w+)', cypher)
        for label in label_pattern:
            if label not in VALID_LABELS and label not in VALID_PROPERTIES:
                # Could be an alias, check if it looks like a label
                if label[0].isupper():
                    issues.append(f"Unknown label used: {label}")

        # Check for unknown relationship types
        rel_pattern = re.findall(r'\[:(\w+)', cypher)
        for rel in rel_pattern:
            if rel not in VALID_RELATIONSHIPS:
                issues.append(f"Unknown relationship type: {rel}")

        risk_level = "low"
        if issues:
            risk_level = "high" if any("Destructive" in i for i in issues) else "medium"

        return {
            "is_valid": len(issues) == 0,
            "issues": issues,
            "risk_level": risk_level,
        }

    def check_response(self, query: str, cypher: str, result: str) -> dict:
        """
        Check an LLM response for potential hallucination.

        Args:
            query: Original user query.
            cypher: Generated Cypher query.
            result: LLM's final answer.

        Returns:
            dict with 'is_reliable', 'confidence', 'warnings'.
        """
        warnings = []
        confidence = 1.0

        # Validate the Cypher
        cypher_check = self.validate_cypher(cypher)
        if not cypher_check["is_valid"]:
            warnings.extend(cypher_check["issues"])
            confidence -= 0.3

        # Check if the result mentions entities not in our graph
        result_lower = result.lower()

        # Look for drug names mentioned in the answer that aren't in our graph
        # Simple heuristic: check for capitalized words that could be drug names
        words = re.findall(r'\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*\b', result)
        for word in words:
            word_lower = word.lower()
            if (
                word_lower not in self._drug_names
                and word_lower not in self._condition_names
                and word_lower not in {
                    "no", "the", "drug", "condition", "side", "effect",
                    "interaction", "patient", "medical", "information",
                    "based", "knowledge", "graph", "warning", "note",
                    "severe", "moderate", "mild", "common", "rare",
                    "disclaimer", "educational", "purposes",
                }
            ):
                # Not necessarily a hallucination, but flag it
                pass  # Allow proper nouns that may be part of the answer

        # Check for empty/no-data responses
        no_data_phrases = [
            "no information found",
            "no data available",
            "could not find",
            "not available in",
            "no results",
        ]
        if any(phrase in result_lower for phrase in no_data_phrases):
            confidence = 0.5
            warnings.append("Query returned no results from the graph")

        # Check for generic/vague answers
        vague_phrases = [
            "generally",
            "it is commonly known",
            "studies have shown",
            "research suggests",
            "it is believed",
        ]
        for phrase in vague_phrases:
            if phrase in result_lower:
                warnings.append(
                    f"Response contains vague language ('{phrase}') "
                    "which may indicate hallucination"
                )
                confidence -= 0.15

        return {
            "is_reliable": confidence >= 0.6 and len(warnings) <= 1,
            "confidence": round(max(0.0, min(1.0, confidence)), 2),
            "warnings": warnings,
        }
