"""
Drug Interaction Service
========================
Business logic layer for drug interaction queries.
Provides structured, pre-validated query methods
for common use cases.
"""

import logging
from graph.queries import CypherQueryTemplates

logger = logging.getLogger(__name__)


class DrugInteractionService:
    """Service for executing drug interaction queries against the knowledge graph."""

    def __init__(self, graph):
        self.graph = graph

    def get_interactions(self, drug_name: str) -> list[dict]:
        """Get all interactions for a given drug."""
        try:
            query = CypherQueryTemplates.drug_interactions(drug_name)
            results = self.graph.query(query)
            logger.info("Found %d interactions for %s", len(results), drug_name)
            return results
        except Exception as e:
            logger.error("Error querying interactions for %s: %s", drug_name, str(e))
            return []

    def get_drugs_for_condition(self, condition: str) -> list[dict]:
        """Get all drugs that treat a given condition."""
        try:
            query = CypherQueryTemplates.drugs_for_condition(condition)
            results = self.graph.query(query)
            logger.info("Found %d drugs for condition: %s", len(results), condition)
            return results
        except Exception as e:
            logger.error("Error querying drugs for %s: %s", condition, str(e))
            return []

    def get_interactions_for_condition(
        self, drug_name: str, condition: str
    ) -> list[dict]:
        """
        Multi-hop: Find interactions of a drug relevant to patients
        with a specific condition.
        """
        try:
            query = CypherQueryTemplates.drug_interactions_for_condition(
                drug_name, condition
            )
            results = self.graph.query(query)
            logger.info(
                "Found %d conditional interactions for %s with %s",
                len(results), drug_name, condition,
            )
            return results
        except Exception as e:
            logger.error(
                "Error in conditional interaction query: %s", str(e)
            )
            return []

    def get_side_effects(self, drug_name: str) -> list[dict]:
        """Get side effects for a given drug."""
        try:
            query = CypherQueryTemplates.side_effects_chain(drug_name)
            results = self.graph.query(query)
            return results
        except Exception as e:
            logger.error("Error querying side effects for %s: %s", drug_name, str(e))
            return []

    def get_risk_assessment(self, drug_name: str) -> list[dict]:
        """Multi-hop: Complete risk profile with interaction side effects."""
        try:
            query = CypherQueryTemplates.multi_hop_risk_assessment(drug_name)
            results = self.graph.query(query)
            return results
        except Exception as e:
            logger.error("Error in risk assessment for %s: %s", drug_name, str(e))
            return []

    def get_condition_drug_map(self, condition: str) -> list[dict]:
        """Multi-hop: All drugs for a condition and their inter-interactions."""
        try:
            query = CypherQueryTemplates.condition_drug_interaction_map(condition)
            results = self.graph.query(query)
            return results
        except Exception as e:
            logger.error("Error in condition drug map for %s: %s", condition, str(e))
            return []

    def get_all_drugs(self) -> list[str]:
        """Get a list of all drug names in the graph."""
        try:
            results = self.graph.query(
                "MATCH (d:Drug) RETURN d.name AS name ORDER BY d.name"
            )
            return [r["name"] for r in results]
        except Exception:
            return []

    def get_all_conditions(self) -> list[str]:
        """Get a list of all condition names in the graph."""
        try:
            results = self.graph.query(
                "MATCH (c:Condition) RETURN c.name AS name ORDER BY c.name"
            )
            return [r["name"] for r in results]
        except Exception:
            return []

    def get_graph_stats(self) -> dict:
        """Get statistics about the knowledge graph."""
        try:
            stats = {}
            stats["drugs"] = self.graph.query(
                "MATCH (d:Drug) RETURN count(d) AS c"
            )[0]["c"]
            stats["conditions"] = self.graph.query(
                "MATCH (c:Condition) RETURN count(c) AS c"
            )[0]["c"]
            stats["side_effects"] = self.graph.query(
                "MATCH (s:SideEffect) RETURN count(s) AS c"
            )[0]["c"]
            stats["relationships"] = self.graph.query(
                "MATCH ()-[r]->() RETURN count(r) AS c"
            )[0]["c"]
            return stats
        except Exception:
            return {
                "drugs": 0, "conditions": 0,
                "side_effects": 0, "relationships": 0,
            }
