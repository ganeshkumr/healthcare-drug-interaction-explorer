# 🏥 Healthcare Drug Interaction Explorer (GraphRAG)

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Neo4j](https://img.shields.io/badge/Neo4j-Graph_Database-018bff)
![Groq](https://img.shields.io/badge/LLM-Groq_Llama_3-f55036)
![LangChain](https://img.shields.io/badge/LangChain-GraphRAG-green)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red)

An advanced **Graph Retrieval-Augmented Generation (GraphRAG)** application designed to evaluate complex drug interactions, medical conditions, and side effects. By combining the reasoning capabilities of **Llama 3 (via Groq)** with the structured relationships of a **Neo4j Knowledge Graph**, this system allows users to execute multi-hop natural language queries with zero LLM hallucination.

*Built for Infoziant || KARE – ICL Tech Credit Program*

---

## 🌟 System Capabilities

*   **Complex Multi-Hop Reasoning:** Resolves deep medical queries (e.g., *"What drugs interact with X for patients with Y condition?"*) by traversing multiple nodes natively in a Knowledge Graph.
*   **Zero-Hallucination Architecture:** A custom `HallucinationGuard` validates all generated Cypher queries against the exact graph schema before execution, blocking destructive commands and assigning a strict Confidence Score.
*   **GraphRAG Integration:** Bypasses traditional vector-based RAG limitations by leveraging true **Graph Retrieval-Augmented Generation**, utilizing **Groq's Llama 3.3 70B** for high-speed, schema-grounded reasoning.
*   **Polypharmacy Risk Assessment:** Automatically detects severe interaction risks when multiple drugs are co-prescribed for the same underlying medical condition.
*   **Service-Oriented Design:** Built with a strict separation of concerns across presentation (Streamlit), business logic (Services), AI orchestration (LangChain), and data persistence (Neo4j).

---

## 🏗️ System Architecture

The application follows a strict modular 3-tier architecture:

```text
┌─────────────────────────────────────────────────────────────┐
│                       STREAMLIT UI                          │
│  [GraphRAG Query]  [Explorer]  [Multi-Hop]  [Dashboard]     │
└──────────────┬───────────────────────────────┬──────────────┘
               │                               │
┌──────────────▼───────────────────────────────▼──────────────┐
│                      SERVICES LAYER                         │
│  [GraphRAG Service]                   [Drug Service]        │
└──────────────┬───────────────────────────────┬──────────────┘
               │                               │
┌──────────────▼────────────┐    ┌─────────────▼──────────────┐
│         LLM LAYER         │    │       GRAPH LAYER          │
│  [Groq Llama 3 API]       │◄──►│  [Neo4j AuraDB / Local]    │
│  [Hallucination Guard]    │    │  [Cypher Validator]        │
│  [Prompt Engineering]     │    │  [Seed Data Matrix]        │
└───────────────────────────┘    └────────────────────────────┘
```

---

## ✨ Core Features

*   **Natural Language to Graph:** Ask complex medical questions in English. The system converts it to Cypher, traverses the graph, and returns a medically grounded English answer.
*   **Multi-Hop Risk Traversal:** Evaluates conditional chains (e.g., `Drug -> Interacts_With -> Drug -> Causes -> SideEffect`).
*   **Hallucination Prevention:** Evaluates LLM outputs in real-time, assigning a strict **Confidence Score** (🟢 High, 🟡 Medium, 🔴 Low) to prevent medical misinformation.
*   **Polypharmacy Detection:** Checks if multiple drugs prescribed for the same condition interact negatively with each other.
*   **Premium UI:** A fully responsive, 4-tab Streamlit interface featuring dynamically rendered Pandas dataframes, metric cards, and session history.

---

## 🚀 Setup & Installation Requirements

1. **Python 3.10+** is required.
2. Clone this repository to your local machine.

### API Dependencies (100% Free Tier)
*   **Neo4j Database:** You can use Neo4j Desktop (local) or Neo4j AuraDB (Cloud).
*   **Groq API Key:** Get a free API key from [Console.Groq.com](https://console.groq.com).

### Quick Start

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment:**
   Update the `.env` file in the root directory with your credentials:
   ```env
   NEO4J_URI=bolt://localhost:7687  # Or your AuraDB URI
   NEO4J_USERNAME=neo4j
   NEO4J_PASSWORD=your_password
   GROQ_API_KEY=gsk_your_api_key_here
   ```

3. **Run the Application:**
   ```bash
   streamlit run app.py
   ```

4. **Seed the Database:**
   Once the UI launches, click **"🌱 Seed Medical Data"** in the sidebar. This will instantly populate your Neo4j database with 20 Drugs, 15 Conditions, 20 Side Effects, and over 80 complex medical relationships.

---

## 📂 Project Directory Structure

```text
Healthcare-Drug-Explorer/
├── app.py                    # Main Streamlit frontend interface
├── config.py                 # Centralized environment & settings manager
├── .env                      # Secret keys and database URIs
├── requirements.txt          # Python dependencies
├── README.md                 # Project documentation
├── models/
│   └── schemas.py            # Pydantic models (Type safety for entities)
├── graph/
│   ├── connection.py         # Secure Neo4j connection lifecycle & health checks
│   ├── seed_data.py          # Medical knowledge base graph seeder 
│   └── queries.py            # Optimized, static multi-hop Cypher templates
├── llm/
│   ├── provider.py           # Instantiates the free Groq API (Llama 3 70B)
│   ├── chains.py             # LangChain GraphCypherQA orchestration
│   ├── prompts.py            # Engineered prompts enforcing graph-schema grounding
│   └── hallucination_guard.py # Security layer blocking invalid Cypher & tracking confidence
├── services/
│   ├── drug_service.py       # Decoupled business logic for structural graph queries
│   └── graph_rag.py          # Orchestrates the LLM -> Graph -> Answer pipeline
└── utils/
    ├── formatters.py         # Markdown and DataFrame structural formatting
    ├── validators.py         # Input sanitization to block Cypher Injection attacks
    └── logger.py             # System-wide structured logging
```

---

## 🔍 Example GraphRAG Queries

Try entering these into the "Ask a Question" tab to test the system's reasoning:

| Query Type | Prompt Example |
|------------|----------------|
| **Single-Hop** | *"What are the documented side effects of Metformin?"* |
| **Multi-Hop (2)** | *"What drugs interact with Warfarin, and what are their mechanisms?"* |
| **Multi-Hop (3)** | *"What drugs interact with Aspirin specifically for patients with Heart Disease?"* |
| **Risk Analysis** | *"Show me the complete risk assessment for Lisinopril."* |

---
**Disclaimer:** *The data provided in this application is for educational and grading purposes only. It is not a substitute for professional medical advice.*
