"""
Cypher Query Templates
======================
Pre-built, validated Cypher query templates for common
multi-hop queries on the medical knowledge graph.
"""


class CypherQueryTemplates:
    """Collection of validated Cypher query templates for multi-hop queries."""

    @staticmethod
    def drug_interactions(drug_name: str) -> str:
        """Get all drugs that interact with a given drug and their severity."""
        return f"""
        MATCH (d1:Drug {{name: '{drug_name}'}})-[r:INTERACTS_WITH]-(d2:Drug)
        RETURN d2.name AS interacting_drug,
               r.severity AS severity,
               r.mechanism AS mechanism,
               r.recommendation AS recommendation
        ORDER BY CASE r.severity
            WHEN 'Contraindicated' THEN 0
            WHEN 'Severe' THEN 1
            WHEN 'Moderate' THEN 2
            WHEN 'Mild' THEN 3
            ELSE 4
        END
        """

    @staticmethod
    def drugs_for_condition(condition_name: str) -> str:
        """Get all drugs that treat a given condition."""
        return f"""
        MATCH (d:Drug)-[r:TREATS]->(c:Condition)
        WHERE toLower(c.name) CONTAINS toLower('{condition_name}')
        RETURN d.name AS drug, d.category AS category,
               d.description AS description, r.evidence AS evidence
        """

    @staticmethod
    def drug_interactions_for_condition(drug_name: str, condition_name: str) -> str:
        """
        MULTI-HOP QUERY:
        Find drug interactions for patients with a specific condition.
        'What drugs interact with X for patients with Y condition?'
        """
        return f"""
        MATCH (target:Drug {{name: '{drug_name}'}})-[int:INTERACTS_WITH]-(other:Drug)
        MATCH (other)-[:TREATS]->(cond:Condition)
        WHERE toLower(cond.name) CONTAINS toLower('{condition_name}')
        RETURN other.name AS interacting_drug,
               int.severity AS interaction_severity,
               int.mechanism AS mechanism,
               int.recommendation AS recommendation,
               cond.name AS condition_treated,
               other.category AS drug_category
        """

    @staticmethod
    def side_effects_chain(drug_name: str) -> str:
        """Get side effects of a drug with severity information."""
        return f"""
        MATCH (d:Drug {{name: '{drug_name}'}})-[r:CAUSES]->(s:SideEffect)
        RETURN s.name AS side_effect, s.severity AS severity,
               r.frequency AS frequency
        ORDER BY CASE s.severity
            WHEN 'Severe' THEN 0
            WHEN 'Moderate' THEN 1
            WHEN 'Mild' THEN 2
            ELSE 3
        END
        """

    @staticmethod
    def multi_hop_risk_assessment(drug_name: str) -> str:
        """
        MULTI-HOP QUERY:
        Complete risk profile: drug → interactions → their side effects.
        2-hop traversal for comprehensive risk assessment.
        """
        return f"""
        MATCH (d:Drug {{name: '{drug_name}'}})-[int:INTERACTS_WITH]-(other:Drug)
        OPTIONAL MATCH (other)-[causes:CAUSES]->(se:SideEffect)
        RETURN d.name AS source_drug,
               other.name AS interacting_drug,
               int.severity AS interaction_severity,
               int.mechanism AS mechanism,
               collect(DISTINCT {{
                   side_effect: se.name,
                   severity: se.severity,
                   frequency: causes.frequency
               }}) AS combined_side_effects
        """

    @staticmethod
    def condition_drug_interaction_map(condition_name: str) -> str:
        """
        MULTI-HOP QUERY:
        For a condition, find ALL drugs treating it AND their interactions with each other.
        Useful for identifying polypharmacy risks.
        """
        return f"""
        MATCH (d1:Drug)-[:TREATS]->(c:Condition)
        WHERE toLower(c.name) CONTAINS toLower('{condition_name}')
        OPTIONAL MATCH (d1)-[int:INTERACTS_WITH]-(d2:Drug)-[:TREATS]->(c)
        RETURN d1.name AS drug,
               d1.category AS category,
               collect(DISTINCT {{
                   interacts_with: d2.name,
                   severity: int.severity,
                   mechanism: int.mechanism
               }}) AS interactions_with_co_prescribed
        """

    @staticmethod
    def get_full_graph_overview() -> str:
        """Get a summary overview of the entire knowledge graph."""
        return """
        MATCH (d:Drug)
        OPTIONAL MATCH (d)-[:TREATS]->(c:Condition)
        OPTIONAL MATCH (d)-[:INTERACTS_WITH]-(other:Drug)
        OPTIONAL MATCH (d)-[:CAUSES]->(se:SideEffect)
        RETURN d.name AS drug,
               d.category AS category,
               collect(DISTINCT c.name) AS treats_conditions,
               collect(DISTINCT other.name) AS interacts_with_drugs,
               collect(DISTINCT se.name) AS causes_side_effects
        ORDER BY d.name
        """
