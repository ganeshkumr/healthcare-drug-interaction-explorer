"""
GraphRAG Chain
==============
Implements Graph-based Retrieval-Augmented Generation (GraphRAG):
1. User query → Entity extraction
2. Entities → Cypher query generation (grounded in schema)
3. Cypher execution → Graph traversal results
4. Results → LLM answer synthesis (grounded in data)

This is the core GraphRAG pipeline that combines the power of
knowledge graphs with LLM reasoning.
"""

import logging
from langchain_neo4j import GraphCypherQAChain
from llm.provider import get_llm
from llm.prompts import CYPHER_GENERATION_PROMPT, QA_GENERATION_PROMPT

logger = logging.getLogger(__name__)


def get_graphrag_chain(graph) -> GraphCypherQAChain:
    """
    Build the GraphRAG chain that:
    1. Takes a natural language question
    2. Generates a Cypher query using the graph schema
    3. Executes the Cypher against Neo4j
    4. Synthesizes a natural language answer from results

    Args:
        graph: Neo4jGraph connection instance.

    Returns:
        GraphCypherQAChain: The configured chain.
    """
    llm = get_llm()

    chain = GraphCypherQAChain.from_llm(
        # Use the same LLM for Cypher generation and answer synthesis
        cypher_llm=llm,
        qa_llm=llm,
        graph=graph,
        cypher_prompt=CYPHER_GENERATION_PROMPT,
        qa_prompt=QA_GENERATION_PROMPT,
        verbose=True,
        return_intermediate_steps=True,  # For debugging & hallucination check
        validate_cypher=True,            # Validate Cypher before execution
        top_k=25,                        # Limit results
        allow_dangerous_requests=True,
    )

    logger.info("GraphRAG chain initialized successfully.")
    return chain
