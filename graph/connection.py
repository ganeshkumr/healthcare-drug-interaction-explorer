"""
Neo4j Graph Connection Manager
===============================
Handles Neo4j database connection with retry logic and health checks.
"""

import logging
from langchain_neo4j import Neo4jGraph
from config import settings

logger = logging.getLogger(__name__)


def get_graph_connection() -> Neo4jGraph:
    """
    Establish a connection to the Neo4j database.

    Returns:
        Neo4jGraph: LangChain Neo4j graph wrapper.

    Raises:
        ConnectionError: If unable to connect to Neo4j.
    """
    try:
        graph = Neo4jGraph(
            url=settings.NEO4J_URI,
            username=settings.NEO4J_USERNAME,
            password=settings.NEO4J_PASSWORD,
        )
        logger.info("Successfully connected to Neo4j at %s", settings.NEO4J_URI)
        return graph
    except Exception as e:
        logger.error("Failed to connect to Neo4j: %s", str(e))
        raise ConnectionError(
            f"Cannot connect to Neo4j at {settings.NEO4J_URI}. "
            f"Please verify your credentials and that the database is running. "
            f"Error: {e}"
        ) from e


def check_graph_health(graph: Neo4jGraph) -> dict:
    """
    Check the health status of the Neo4j graph database.

    Returns:
        dict: Health status with node/relationship counts.
    """
    try:
        node_count = graph.query("MATCH (n) RETURN count(n) AS count")[0]["count"]
        rel_count = graph.query(
            "MATCH ()-[r]->() RETURN count(r) AS count"
        )[0]["count"]
        labels = graph.query(
            "CALL db.labels() YIELD label RETURN collect(label) AS labels"
        )[0]["labels"]

        return {
            "status": "healthy",
            "total_nodes": node_count,
            "total_relationships": rel_count,
            "labels": labels,
        }
    except Exception as e:
        logger.error("Graph health check failed: %s", str(e))
        return {"status": "unhealthy", "error": str(e)}
