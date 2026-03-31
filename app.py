"""
Healthcare Drug Interaction Explorer
=====================================
Main Streamlit application with multi-tab interface:
- 🔍 Natural Language Query (GraphRAG)
- 💊 Drug Interaction Explorer
- 📊 Knowledge Graph Dashboard
- ⚙️ Admin Panel

Built with: GraphRAG, Neo4j, LangChain, Groq (Free LLM)
Key Concepts: Knowledge Graphs, Multi-hop Queries, Hallucination Guard
"""

import streamlit as st
import pandas as pd
import json

from config import settings
from graph.connection import get_graph_connection, check_graph_health
from graph.seed_data import seed_knowledge_graph
from services.drug_service import DrugInteractionService
from services.graph_rag import GraphRAGService
from utils.formatters import (
    format_response,
    format_interaction_table,
    format_side_effects_table,
)
from utils.validators import sanitize_input, validate_query
from utils.logger import setup_logging

# ── Setup ────────────────────────────────────────────────────────────
setup_logging()

st.set_page_config(
    page_title=settings.APP_TITLE,
    page_icon=settings.APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS for Premium Look ──────────────────────────────────────
st.markdown("""
<style>
    /* Main header styling */
    .main-header {
        background: linear-gradient(135deg, #0f4c81 0%, #1a73e8 50%, #4285f4 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        color: white;
        text-align: center;
    }
    .main-header h1 {
        color: white !important;
        margin: 0;
        font-size: 2rem;
    }
    .main-header p {
        color: #b3d4fc;
        margin: 0.5rem 0 0 0;
        font-size: 1rem;
    }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #1e3a5f, #2d5f8a);
        padding: 1.2rem;
        border-radius: 10px;
        text-align: center;
        color: white;
        border: 1px solid #3a7bd5;
    }
    .metric-card h3 {
        color: #80c0ff !important;
        margin: 0;
        font-size: 2rem;
    }
    .metric-card p {
        color: #b3d4fc;
        margin: 0.3rem 0 0 0;
        font-size: 0.9rem;
    }

    /* Severity badges */
    .severity-severe {
        background-color: #ff4444;
        color: white;
        padding: 2px 10px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
    }
    .severity-moderate {
        background-color: #ffaa00;
        color: #333;
        padding: 2px 10px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
    }
    .severity-mild {
        background-color: #44bb44;
        color: white;
        padding: 2px 10px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
    }

    /* Query box */
    .stTextInput > div > div > input {
        border: 2px solid #3a7bd5;
        border-radius: 8px;
    }

    /* Info boxes */
    .info-box {
        background: #0e1a2b;
        border-left: 4px solid #3a7bd5;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin: 0.5rem 0;
    }

    /* Hide streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ── Initialize Session State ─────────────────────────────────────────
if "graph" not in st.session_state:
    st.session_state.graph = None
if "drug_service" not in st.session_state:
    st.session_state.drug_service = None
if "rag_service" not in st.session_state:
    st.session_state.rag_service = None
if "query_history" not in st.session_state:
    st.session_state.query_history = []
if "connected" not in st.session_state:
    st.session_state.connected = False


# ── Connection Setup ─────────────────────────────────────────────────
def initialize_services():
    """Initialize all service connections."""
    try:
        graph = get_graph_connection()
        st.session_state.graph = graph
        st.session_state.drug_service = DrugInteractionService(graph)
        st.session_state.rag_service = GraphRAGService(graph)
        st.session_state.connected = True
        return True
    except Exception as e:
        st.error(f"❌ Failed to connect: {str(e)}")
        st.session_state.connected = False
        return False


# ── Header ───────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>💊 Healthcare Drug Interaction Explorer</h1>
    <p>GraphRAG-powered Knowledge Graph • Multi-hop Drug Interaction Analysis • Neo4j + Groq LLM</p>
</div>
""", unsafe_allow_html=True)


# ── Sidebar ──────────────────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ Control Panel")

    # Connection Status
    st.subheader("🔌 Database Connection")
    if st.button("🔄 Connect to Neo4j", use_container_width=True):
        with st.spinner("Connecting..."):
            initialize_services()

    if st.session_state.connected:
        st.success("✅ Connected to Neo4j")

        # Graph Health
        health = check_graph_health(st.session_state.graph)
        if health["status"] == "healthy":
            st.metric("Total Nodes", health["total_nodes"])
            st.metric("Total Relationships", health["total_relationships"])
        else:
            st.warning("Graph health check failed")
    else:
        st.warning("⚠️ Not connected. Click 'Connect to Neo4j'")

    st.divider()

    # Seed Data
    st.subheader("📦 Knowledge Graph Data")
    if st.button("🌱 Seed Medical Data", use_container_width=True):
        if st.session_state.connected:
            with st.spinner("Seeding knowledge graph..."):
                stats = seed_knowledge_graph(st.session_state.graph)
                # Reinitialize services to refresh schema
                initialize_services()
                st.success("✅ Knowledge Graph Seeded!")
                st.json(stats)
        else:
            st.error("Connect to Neo4j first!")

    st.divider()

    # Configuration Info
    st.subheader("ℹ️ Configuration")
    config_errors = settings.validate()
    if config_errors:
        for err in config_errors:
            st.error(f"⚠️ {err}")
    else:
        st.success("✅ All configs valid")
    st.caption(f"**LLM Model:** {settings.LLM_MODEL}")
    st.caption(f"**Neo4j URI:** {settings.NEO4J_URI}")

    st.divider()

    # Query History
    st.subheader("📜 Query History")
    if st.session_state.query_history:
        for i, item in enumerate(reversed(st.session_state.query_history[-10:])):
            conf = item.get("confidence", 0)
            emoji = "🟢" if conf >= 0.8 else ("🟡" if conf >= 0.6 else "🔴")
            st.caption(f"{emoji} {item['query'][:50]}...")
    else:
        st.caption("No queries yet.")


# ── Main Content — Tabs ──────────────────────────────────────────────
if not st.session_state.connected:
    st.info(
        "👋 **Welcome!** Click **'Connect to Neo4j'** in the sidebar to get started.\n\n"
        "Then click **'Seed Medical Data'** to populate the knowledge graph."
    )
    st.stop()

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "🔍 Ask a Question (GraphRAG)",
    "💊 Drug Explorer",
    "🗺️ Multi-Hop Analysis",
    "📊 Knowledge Graph Overview",
])

# ═══════════════════════════════════════════════════════════════════════
# TAB 1: Natural Language Query (GraphRAG)
# ═══════════════════════════════════════════════════════════════════════
with tab1:
    st.subheader("🔍 Natural Language Query — Powered by GraphRAG")
    st.markdown(
        "Ask any medical question in plain English. The system will:\n"
        "1. **Extract entities** from your query\n"
        "2. **Generate Cypher** to traverse the knowledge graph\n"
        "3. **Retrieve relevant data** from Neo4j\n"
        "4. **Synthesize an answer** using LLM (grounded in graph data)\n"
        "5. **Check for hallucination** and provide a confidence score"
    )

    # Example queries
    with st.expander("💡 Example Queries (click to expand)"):
        examples = [
            "What drugs interact with Warfarin?",
            "What are the side effects of Metformin?",
            "Which drugs treat Hypertension?",
            "What drugs interact with Aspirin for patients with Heart Disease?",
            "Show me the risk assessment for Warfarin interactions",
            "What drugs are used for Depression and their side effects?",
            "Does Omeprazole interact with Clopidogrel?",
            "What are the severe interactions in the database?",
        ]
        for ex in examples:
            st.code(ex, language=None)

    user_query = st.text_input(
        "Enter your medical question:",
        placeholder="e.g., What drugs interact with Warfarin for patients with Heart Disease?",
        key="graphrag_query",
    )

    col_query, col_clear = st.columns([4, 1])
    with col_query:
        query_btn = st.button("🔍 Search Knowledge Graph", use_container_width=True, type="primary")
    with col_clear:
        clear_btn = st.button("🗑️ Clear", use_container_width=True)

    if clear_btn:
        st.session_state.query_history = []
        st.rerun()

    if query_btn and user_query:
        # Validate and sanitize
        sanitized = sanitize_input(user_query)
        is_valid, error_msg = validate_query(sanitized)

        if not is_valid:
            st.error(f"⚠️ {error_msg}")
        else:
            with st.spinner("🧠 Running GraphRAG pipeline..."):
                result = st.session_state.rag_service.query(sanitized)

                # Store in history
                st.session_state.query_history.append({
                    "query": sanitized,
                    "confidence": result.confidence,
                })

                # Display result
                st.markdown("---")
                st.markdown("### 📋 Answer")
                formatted = format_response(result)
                st.markdown(formatted)

                # Show debug info in expander
                with st.expander("🔧 Debug: Generated Cypher & Raw Data"):
                    st.markdown("**Generated Cypher Query:**")
                    st.code(result.cypher_generated or "N/A", language="cypher")

                    st.markdown("**Raw Graph Result:**")
                    if result.raw_result:
                        st.json(result.raw_result)
                    else:
                        st.info("No raw data returned")

                    st.markdown(
                        f"**Hallucination Check:** "
                        f"{'⚠️ Potential hallucination detected' if result.is_hallucination else '✅ Reliable'}"
                    )


# ═══════════════════════════════════════════════════════════════════════
# TAB 2: Drug Explorer (Structured Queries)
# ═══════════════════════════════════════════════════════════════════════
with tab2:
    st.subheader("💊 Drug Interaction Explorer")

    drug_service = st.session_state.drug_service
    all_drugs = drug_service.get_all_drugs()
    all_conditions = drug_service.get_all_conditions()

    if not all_drugs:
        st.warning("No drugs found. Please seed the database first.")
    else:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 🔗 Drug Interactions")
            selected_drug = st.selectbox(
                "Select a drug:", all_drugs, key="interaction_drug"
            )

            if st.button("Show Interactions", key="btn_interactions"):
                interactions = drug_service.get_interactions(selected_drug)
                if interactions:
                    df = format_interaction_table(interactions)
                    st.dataframe(df, use_container_width=True, hide_index=True)
                else:
                    st.info(f"No interactions found for {selected_drug}")

        with col2:
            st.markdown("#### ⚠️ Side Effects")
            selected_drug_se = st.selectbox(
                "Select a drug:", all_drugs, key="side_effect_drug"
            )

            if st.button("Show Side Effects", key="btn_side_effects"):
                side_effects = drug_service.get_side_effects(selected_drug_se)
                if side_effects:
                    df = format_side_effects_table(side_effects)
                    st.dataframe(df, use_container_width=True, hide_index=True)
                else:
                    st.info(f"No side effects recorded for {selected_drug_se}")

        st.divider()

        # Condition-based drug lookup
        st.markdown("#### 🏥 Drugs by Condition")
        selected_condition = st.selectbox(
            "Select a condition:", all_conditions, key="condition_select"
        )

        if st.button("Show Treatment Options", key="btn_treatments"):
            treatments = drug_service.get_drugs_for_condition(selected_condition)
            if treatments:
                df = pd.DataFrame(treatments)
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info(f"No treatments found for {selected_condition}")


# ═══════════════════════════════════════════════════════════════════════
# TAB 3: Multi-Hop Analysis
# ═══════════════════════════════════════════════════════════════════════
with tab3:
    st.subheader("🗺️ Multi-Hop Query Analysis")
    st.markdown(
        "Perform **multi-hop traversals** across the knowledge graph to answer "
        "complex questions like *'What drugs interact with X for patients with Y?'*"
    )

    drug_service = st.session_state.drug_service
    all_drugs = drug_service.get_all_drugs()
    all_conditions = drug_service.get_all_conditions()

    if not all_drugs:
        st.warning("No data found. Please seed the database first.")
    else:
        st.markdown("---")

        # ── Multi-hop: Drug + Condition ──
        st.markdown("### 🔗 Drug Interactions for a Specific Condition")
        st.caption(
            "**Multi-hop pattern:** Drug → INTERACTS_WITH → Drug → TREATS → Condition"
        )

        mh_col1, mh_col2 = st.columns(2)
        with mh_col1:
            mh_drug = st.selectbox("Select Drug:", all_drugs, key="mh_drug")
        with mh_col2:
            mh_condition = st.selectbox("Select Condition:", all_conditions, key="mh_condition")

        if st.button("🔍 Find Conditional Interactions", use_container_width=True, key="mh_btn"):
            results = drug_service.get_interactions_for_condition(mh_drug, mh_condition)
            if results:
                st.success(
                    f"Found {len(results)} interactions for **{mh_drug}** "
                    f"relevant to patients with **{mh_condition}**"
                )
                df = pd.DataFrame(results)
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info(
                    f"No interactions found for {mh_drug} that are relevant "
                    f"to patients with {mh_condition}."
                )

        st.markdown("---")

        # ── Multi-hop: Risk Assessment ──
        st.markdown("### ⚠️ Complete Risk Assessment")
        st.caption(
            "**Multi-hop pattern:** Drug → INTERACTS_WITH → Drug → CAUSES → SideEffect (2-hop)"
        )

        risk_drug = st.selectbox("Select Drug for Risk Assessment:", all_drugs, key="risk_drug")

        if st.button("🔬 Generate Risk Report", use_container_width=True, key="risk_btn"):
            results = drug_service.get_risk_assessment(risk_drug)
            if results:
                st.success(f"Risk assessment for **{risk_drug}**")
                for item in results:
                    severity = item.get("interaction_severity", "Unknown")
                    sev_emoji = {"Severe": "🔴", "Moderate": "🟡", "Mild": "🟢"}.get(
                        severity, "⚪"
                    )

                    with st.expander(
                        f"{sev_emoji} Interaction with {item.get('interacting_drug', 'Unknown')} "
                        f"— Severity: {severity}"
                    ):
                        st.markdown(f"**Mechanism:** {item.get('mechanism', 'N/A')}")

                        combined_se = item.get("combined_side_effects", [])
                        if combined_se:
                            valid_se = [
                                se for se in combined_se
                                if se.get("side_effect") is not None
                            ]
                            if valid_se:
                                st.markdown("**Combined Side Effects from interacting drug:**")
                                se_df = pd.DataFrame(valid_se)
                                st.dataframe(se_df, use_container_width=True, hide_index=True)
            else:
                st.info(f"No risk data found for {risk_drug}")

        st.markdown("---")

        # ── Multi-hop: Condition Drug Map ──
        st.markdown("### 🗺️ Condition Treatment Map (Polypharmacy Check)")
        st.caption(
            "**Multi-hop pattern:** Drug → TREATS → Condition ← TREATS ← Drug, "
            "then check Drug ↔ INTERACTS_WITH ↔ Drug"
        )

        map_condition = st.selectbox(
            "Select Condition:", all_conditions, key="map_condition"
        )

        if st.button("📋 Generate Treatment Map", use_container_width=True, key="map_btn"):
            results = drug_service.get_condition_drug_map(map_condition)
            if results:
                st.success(f"Treatment map for **{map_condition}**")

                for item in results:
                    drug_name = item.get("drug", "Unknown")
                    category = item.get("category", "")
                    interactions = item.get("interactions_with_co_prescribed", [])

                    valid_interactions = [
                        i for i in interactions
                        if i.get("interacts_with") is not None
                    ]

                    if valid_interactions:
                        st.warning(
                            f"⚠️ **{drug_name}** ({category}) has "
                            f"{len(valid_interactions)} interaction(s) with "
                            "other drugs prescribed for the same condition!"
                        )
                        intdf = pd.DataFrame(valid_interactions)
                        st.dataframe(intdf, use_container_width=True, hide_index=True)
                    else:
                        st.success(
                            f"✅ **{drug_name}** ({category}) — "
                            "No interactions with co-prescribed drugs"
                        )
            else:
                st.info(f"No treatment data found for {map_condition}")


# ═══════════════════════════════════════════════════════════════════════
# TAB 4: Knowledge Graph Overview
# ═══════════════════════════════════════════════════════════════════════
with tab4:
    st.subheader("📊 Knowledge Graph Overview")

    drug_service = st.session_state.drug_service
    stats = drug_service.get_graph_stats()

    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(
            f'<div class="metric-card"><h3>{stats["drugs"]}</h3><p>Drugs</p></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f'<div class="metric-card"><h3>{stats["conditions"]}</h3><p>Conditions</p></div>',
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f'<div class="metric-card"><h3>{stats["side_effects"]}</h3><p>Side Effects</p></div>',
            unsafe_allow_html=True,
        )
    with col4:
        st.markdown(
            f'<div class="metric-card"><h3>{stats["relationships"]}</h3><p>Relationships</p></div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # Full graph data
    st.markdown("### 📋 Complete Drug Database")
    try:
        overview = st.session_state.graph.query(
            """
            MATCH (d:Drug)
            OPTIONAL MATCH (d)-[:TREATS]->(c:Condition)
            OPTIONAL MATCH (d)-[:INTERACTS_WITH]-(other:Drug)
            OPTIONAL MATCH (d)-[:CAUSES]->(se:SideEffect)
            RETURN d.name AS Drug,
                   d.category AS Category,
                   collect(DISTINCT c.name) AS Treats,
                   collect(DISTINCT other.name) AS Interacts_With,
                   collect(DISTINCT se.name) AS Side_Effects
            ORDER BY d.name
            """
        )
        if overview:
            df = pd.DataFrame(overview)
            # Convert lists to comma-separated strings for display
            for col_name in ["Treats", "Interacts_With", "Side_Effects"]:
                if col_name in df.columns:
                    df[col_name] = df[col_name].apply(
                        lambda x: ", ".join(x) if isinstance(x, list) else str(x)
                    )
            st.dataframe(df, use_container_width=True, hide_index=True)
    except Exception as e:
        st.error(f"Error loading overview: {e}")

    st.markdown("---")

    # Graph Schema
    st.markdown("### 🧬 Graph Schema")
    try:
        schema = st.session_state.graph.get_schema
        st.code(schema, language="text")
    except Exception:
        st.info("Schema not available. Try seeding the database first.")


# ── Footer ───────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666; font-size: 0.85rem;'>"
    "⚠️ <b>Disclaimer:</b> This tool is for <b>educational purposes only</b>. "
    "Not a substitute for professional medical advice. "
    "Always consult a healthcare provider before making medication decisions.<br>"
    "Built with GraphRAG | Neo4j | LangChain | Groq (Llama 3.3 70B)"
    "</div>",
    unsafe_allow_html=True,
)