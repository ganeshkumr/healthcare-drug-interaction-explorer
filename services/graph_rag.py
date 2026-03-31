"""
GraphRAG Service
================
Orchestrates the full GraphRAG pipeline:
1. Accept natural language query
2. Generate Cypher via LLM (grounded in schema)
3. Execute against Neo4j
4. Validate results (hallucination guard)
5. Synthesize natural language answer
6. Return structured result with confidence score

This is the CORE of the GraphRAG architecture.
"""

import logging
from models.schemas import QueryResult
from llm.chains import get_graphrag_chain
from llm.hallucination_guard import HallucinationGuard

logger = logging.getLogger(__name__)


class GraphRAGService:
    """
    Graph Retrieval-Augmented Generation service.

    Combines knowledge graph retrieval with LLM reasoning
    while guarding against hallucination.
    """

    def __init__(self, graph):
        self.graph = graph
        self.chain = get_graphrag_chain(graph)
        self.guard = HallucinationGuard(graph)

    def query(self, user_question: str) -> QueryResult:
        """
        Execute a full GraphRAG query pipeline.

        Args:
            user_question: Natural language medical question.

        Returns:
            QueryResult: Structured result with answer, confidence, and metadata.
        """
        logger.info("GraphRAG query: %s", user_question)

        try:
            # Step 1 & 2: Generate Cypher and execute via chain
            raw_result = self.chain.invoke({"query": user_question})

            # Extract intermediate steps
            intermediate_steps = raw_result.get("intermediate_steps", [])
            cypher_query = ""
            graph_result = []

            if intermediate_steps:
                # First step is the generated Cypher
                if len(intermediate_steps) > 0:
                    cypher_query = intermediate_steps[0].get("query", "")
                # Second step is the graph result
                if len(intermediate_steps) > 1:
                    graph_result = intermediate_steps[1].get("context", [])

            final_answer = raw_result.get("result", "No answer generated.")

            # Step 3: Hallucination check
            guard_result = self.guard.check_response(
                query=user_question,
                cypher=cypher_query,
                result=final_answer,
            )

            # Build structured result
            result = QueryResult(
                query=user_question,
                cypher_generated=cypher_query,
                raw_result=graph_result if isinstance(graph_result, list) else [],
                formatted_answer=final_answer,
                confidence=guard_result["confidence"],
                sources=["Neo4j Knowledge Graph"],
                is_hallucination=not guard_result["is_reliable"],
            )

            if guard_result["warnings"]:
                warning_text = "\n\n⚠️ **Reliability Warnings:**\n"
                for w in guard_result["warnings"]:
                    warning_text += f"- {w}\n"
                result.formatted_answer += warning_text

            logger.info(
                "GraphRAG result: confidence=%.2f, reliable=%s",
                result.confidence, guard_result["is_reliable"],
            )
            return result

        except Exception as e:
            logger.error("GraphRAG query failed: %s", str(e))
            return QueryResult(
                query=user_question,
                formatted_answer=(
                    f"❌ An error occurred while processing your query: {str(e)}\n\n"
                    "**Troubleshooting tips:**\n"
                    "- Check that the Neo4j database is running\n"
                    "- Verify your Groq API key is valid\n"
                    "- Try rephrasing your question\n"
                    "- Make sure the graph has been seeded with data"
                ),
                confidence=0.0,
                is_hallucination=True,
            )
