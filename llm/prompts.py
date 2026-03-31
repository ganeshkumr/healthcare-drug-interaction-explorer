"""
Prompt Templates
================
Carefully engineered prompts for:
1. Cypher query generation from natural language
2. Answer synthesis from graph results
3. Multi-hop reasoning instructions

These prompts are critical for reducing hallucination and
ensuring accurate graph queries.
"""

from langchain.prompts import PromptTemplate

# ─── Cypher Generation Prompt ───────────────────────────────────────────
# This prompt guides the LLM to generate valid Cypher queries.
# Includes schema awareness, safety constraints, and multi-hop examples.

CYPHER_GENERATION_TEMPLATE = """You are a Neo4j Cypher expert for a MEDICAL KNOWLEDGE GRAPH.
Your task is to generate a VALID Cypher query to answer the user's medical question.

GRAPH SCHEMA:
{schema}

STRICT RULES:
1. Use ONLY the node labels, relationship types, and properties shown in the schema above.
2. NEVER invent or hallucinate node labels, relationship types, or property names.
3. Use case-insensitive matching with toLower() for name lookups.
4. For drug names, use CONTAINS for partial matching when appropriate.
5. Always return descriptive aliases (AS column_name).
6. Limit results to 25 rows maximum.
7. CRITICAL SYNTAX RULE: Never use `type(node)-[:REL]->(node)` or similar invalid syntax. `type()` is a function that takes a relationship as an argument, e.g., `type(r)`.
8. To return relationship properties, alias the relationship first, e.g., `MATCH (d1)-[r:INTERACTS_WITH]->(d2) RETURN r.severity`.
9. If the question cannot be answered from the schema, return: MATCH (n) WHERE false RETURN 'Query not possible with available data' AS message

MULTI-HOP QUERY PATTERNS:
- Drug interactions for a condition: MATCH (d1:Drug)-[r:INTERACTS_WITH]-(d2:Drug)-[:TREATS]->(c:Condition)
- Risk assessment chain: MATCH (d1:Drug)-[r:INTERACTS_WITH]-(d2:Drug)-[c:CAUSES]->(se:SideEffect)
- Condition treatment options: MATCH (d:Drug)-[:TREATS]->(c:Condition) OPTIONAL MATCH (d)-[:CAUSES]->(se:SideEffect)

QUESTION: {question}

Generate ONLY the Cypher query, nothing else:"""

CYPHER_GENERATION_PROMPT = PromptTemplate(
    input_variables=["schema", "question"],
    template=CYPHER_GENERATION_TEMPLATE,
)


# ─── QA Answer Generation Prompt ────────────────────────────────────────
# This prompt guides the LLM to synthesize a natural language answer
# from the raw graph query results, with hallucination prevention.

QA_GENERATION_TEMPLATE = """You are a knowledgeable medical information assistant.
Your task is to provide a CLEAR, ACCURATE answer based ONLY on the database results provided.

STRICT RULES:
1. Base your answer ONLY on the data provided below. DO NOT add external medical knowledge.
2. If the results are empty, say "No information found in the knowledge graph for this query."
3. Organize information clearly using bullet points and headers when helpful.
4. Highlight any SEVERE drug interactions prominently with a warning.
5. Include severity levels and mechanisms when available.
6. Add a disclaimer that this is for educational purposes only, not medical advice.

USER QUESTION: {question}

DATABASE RESULTS:
{context}

Provide a comprehensive, well-structured answer:"""

QA_GENERATION_PROMPT = PromptTemplate(
    input_variables=["question", "context"],
    template=QA_GENERATION_TEMPLATE,
)


# ─── Entity Extraction Prompt ───────────────────────────────────────────
# Used by the entity extractor service to identify drug/condition names.

ENTITY_EXTRACTION_TEMPLATE = """Extract medical entities from the following text.
Identify any DRUG NAMES and MEDICAL CONDITIONS mentioned.

Text: {text}

Return a JSON object with exactly these keys:
{{
    "drugs": ["list of drug names found"],
    "conditions": ["list of medical conditions found"]
}}

If no entities are found for a category, return an empty list.
Return ONLY the JSON, no other text:"""

ENTITY_EXTRACTION_PROMPT = PromptTemplate(
    input_variables=["text"],
    template=ENTITY_EXTRACTION_TEMPLATE,
)
