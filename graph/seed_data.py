"""
Knowledge Graph Seeder
======================
Seeds the Neo4j database with comprehensive medical knowledge including
drugs, conditions, side effects, and their complex relationships.
This data is extracted/curated from medical literature sources.
"""

import logging

logger = logging.getLogger(__name__)

# ── Comprehensive Medical Knowledge Base ─────────────────────────────
# Based on FDA drug interaction data and medical literature.
# Each relationship is annotated with severity and evidence source.

SEED_CYPHER = """
// ═══════════════════════════════════════════════════════════════
// DRUGS — 20 commonly prescribed medications across categories
// ═══════════════════════════════════════════════════════════════
MERGE (metformin:Drug {name: 'Metformin', category: 'Antidiabetic', description: 'First-line medication for type 2 diabetes, works by decreasing glucose production in the liver'})
MERGE (insulin:Drug {name: 'Insulin', category: 'Antidiabetic', description: 'Hormone used to treat diabetes by regulating blood sugar levels'})
MERGE (aspirin:Drug {name: 'Aspirin', category: 'NSAID', description: 'Pain reliever and anti-inflammatory, also used as blood thinner'})
MERGE (warfarin:Drug {name: 'Warfarin', category: 'Anticoagulant', description: 'Blood thinner used to prevent blood clots'})
MERGE (lisinopril:Drug {name: 'Lisinopril', category: 'ACE Inhibitor', description: 'Treats high blood pressure and heart failure'})
MERGE (atorvastatin:Drug {name: 'Atorvastatin', category: 'Statin', description: 'Lowers cholesterol to reduce risk of heart disease'})
MERGE (amlodipine:Drug {name: 'Amlodipine', category: 'Calcium Channel Blocker', description: 'Treats high blood pressure and angina'})
MERGE (omeprazole:Drug {name: 'Omeprazole', category: 'Proton Pump Inhibitor', description: 'Reduces stomach acid production for GERD treatment'})
MERGE (sertraline:Drug {name: 'Sertraline', category: 'SSRI', description: 'Antidepressant used for depression and anxiety disorders'})
MERGE (amoxicillin:Drug {name: 'Amoxicillin', category: 'Antibiotic', description: 'Broad-spectrum antibiotic for bacterial infections'})
MERGE (ibuprofen:Drug {name: 'Ibuprofen', category: 'NSAID', description: 'Pain reliever and anti-inflammatory'})
MERGE (prednisone:Drug {name: 'Prednisone', category: 'Corticosteroid', description: 'Anti-inflammatory and immunosuppressant'})
MERGE (clopidogrel:Drug {name: 'Clopidogrel', category: 'Antiplatelet', description: 'Prevents blood clots after heart attack or stroke'})
MERGE (levothyroxine:Drug {name: 'Levothyroxine', category: 'Thyroid Hormone', description: 'Treats hypothyroidism by replacing thyroid hormone'})
MERGE (gabapentin:Drug {name: 'Gabapentin', category: 'Anticonvulsant', description: 'Treats nerve pain and seizures'})
MERGE (losartan:Drug {name: 'Losartan', category: 'ARB', description: 'Treats high blood pressure and protects kidneys in diabetes'})
MERGE (hydrochlorothiazide:Drug {name: 'Hydrochlorothiazide', category: 'Diuretic', description: 'Water pill for high blood pressure and fluid retention'})
MERGE (simvastatin:Drug {name: 'Simvastatin', category: 'Statin', description: 'Lowers cholesterol levels'})
MERGE (fluoxetine:Drug {name: 'Fluoxetine', category: 'SSRI', description: 'Antidepressant also known as Prozac'})
MERGE (ciprofloxacin:Drug {name: 'Ciprofloxacin', category: 'Antibiotic', description: 'Fluoroquinolone antibiotic for various bacterial infections'})

// ═══════════════════════════════════════════════════════════════
// CONDITIONS — 15 common medical conditions
// ═══════════════════════════════════════════════════════════════
MERGE (diabetes:Condition {name: 'Type 2 Diabetes', category: 'Metabolic'})
MERGE (hypertension:Condition {name: 'Hypertension', category: 'Cardiovascular'})
MERGE (heartDisease:Condition {name: 'Heart Disease', category: 'Cardiovascular'})
MERGE (depression:Condition {name: 'Depression', category: 'Mental Health'})
MERGE (anxiety:Condition {name: 'Anxiety', category: 'Mental Health'})
MERGE (gerd:Condition {name: 'GERD', category: 'Gastrointestinal'})
MERGE (infection:Condition {name: 'Bacterial Infection', category: 'Infectious'})
MERGE (arthritis:Condition {name: 'Arthritis', category: 'Musculoskeletal'})
MERGE (hypothyroidism:Condition {name: 'Hypothyroidism', category: 'Endocrine'})
MERGE (stroke:Condition {name: 'Stroke', category: 'Cardiovascular'})
MERGE (highCholesterol:Condition {name: 'High Cholesterol', category: 'Metabolic'})
MERGE (seizures:Condition {name: 'Seizures', category: 'Neurological'})
MERGE (neuropathy:Condition {name: 'Neuropathy', category: 'Neurological'})
MERGE (dvt:Condition {name: 'Deep Vein Thrombosis', category: 'Cardiovascular'})
MERGE (asthma:Condition {name: 'Asthma', category: 'Respiratory'})

// ═══════════════════════════════════════════════════════════════
// SIDE EFFECTS — 20 documented side effects with severity
// ═══════════════════════════════════════════════════════════════
MERGE (nausea:SideEffect {name: 'Nausea', severity: 'Mild'})
MERGE (dizziness:SideEffect {name: 'Dizziness', severity: 'Mild'})
MERGE (headache:SideEffect {name: 'Headache', severity: 'Mild'})
MERGE (bleeding:SideEffect {name: 'Bleeding', severity: 'Severe'})
MERGE (lacticAcidosis:SideEffect {name: 'Lactic Acidosis', severity: 'Severe'})
MERGE (hypoglycemia:SideEffect {name: 'Hypoglycemia', severity: 'Moderate'})
MERGE (liverDamage:SideEffect {name: 'Liver Damage', severity: 'Severe'})
MERGE (kidneyDamage:SideEffect {name: 'Kidney Damage', severity: 'Severe'})
MERGE (drowsiness:SideEffect {name: 'Drowsiness', severity: 'Mild'})
MERGE (insomnia:SideEffect {name: 'Insomnia', severity: 'Mild'})
MERGE (rash:SideEffect {name: 'Skin Rash', severity: 'Mild'})
MERGE (stomachUlcer:SideEffect {name: 'Stomach Ulcer', severity: 'Moderate'})
MERGE (cough:SideEffect {name: 'Dry Cough', severity: 'Mild'})
MERGE (muscleWeakness:SideEffect {name: 'Muscle Weakness', severity: 'Moderate'})
MERGE (weightGain:SideEffect {name: 'Weight Gain', severity: 'Mild'})
MERGE (fatigue:SideEffect {name: 'Fatigue', severity: 'Mild'})
MERGE (diarrhea:SideEffect {name: 'Diarrhea', severity: 'Mild'})
MERGE (constipation:SideEffect {name: 'Constipation', severity: 'Mild'})
MERGE (serotoninSyndrome:SideEffect {name: 'Serotonin Syndrome', severity: 'Severe'})
MERGE (hypotension:SideEffect {name: 'Hypotension', severity: 'Moderate'})

// ═══════════════════════════════════════════════════════════════
// RELATIONSHIPS: DRUG -[:TREATS]-> CONDITION
// ═══════════════════════════════════════════════════════════════
MERGE (metformin)-[:TREATS {evidence: 'FDA approved first-line therapy'}]->(diabetes)
MERGE (insulin)-[:TREATS {evidence: 'Standard insulin therapy'}]->(diabetes)
MERGE (aspirin)-[:TREATS {evidence: 'Low-dose cardioprotective'}]->(heartDisease)
MERGE (aspirin)-[:TREATS {evidence: 'Anti-inflammatory'}]->(arthritis)
MERGE (warfarin)-[:TREATS {evidence: 'Anticoagulation therapy'}]->(dvt)
MERGE (warfarin)-[:TREATS {evidence: 'Stroke prevention'}]->(stroke)
MERGE (lisinopril)-[:TREATS {evidence: 'ACE inhibitor therapy'}]->(hypertension)
MERGE (lisinopril)-[:TREATS {evidence: 'Heart failure management'}]->(heartDisease)
MERGE (atorvastatin)-[:TREATS {evidence: 'Statin therapy'}]->(highCholesterol)
MERGE (atorvastatin)-[:TREATS {evidence: 'Cardiovascular risk reduction'}]->(heartDisease)
MERGE (amlodipine)-[:TREATS {evidence: 'Calcium channel blockade'}]->(hypertension)
MERGE (omeprazole)-[:TREATS {evidence: 'Proton pump inhibition'}]->(gerd)
MERGE (sertraline)-[:TREATS {evidence: 'SSRI therapy'}]->(depression)
MERGE (sertraline)-[:TREATS {evidence: 'Anxiolytic effect'}]->(anxiety)
MERGE (amoxicillin)-[:TREATS {evidence: 'Broad-spectrum antibiotic'}]->(infection)
MERGE (ibuprofen)-[:TREATS {evidence: 'NSAID therapy'}]->(arthritis)
MERGE (prednisone)-[:TREATS {evidence: 'Anti-inflammatory'}]->(arthritis)
MERGE (prednisone)-[:TREATS {evidence: 'Immunosuppression'}]->(asthma)
MERGE (clopidogrel)-[:TREATS {evidence: 'Antiplatelet therapy'}]->(heartDisease)
MERGE (clopidogrel)-[:TREATS {evidence: 'Stroke prevention'}]->(stroke)
MERGE (levothyroxine)-[:TREATS {evidence: 'Hormone replacement'}]->(hypothyroidism)
MERGE (gabapentin)-[:TREATS {evidence: 'Neuropathic pain management'}]->(neuropathy)
MERGE (gabapentin)-[:TREATS {evidence: 'Anticonvulsant therapy'}]->(seizures)
MERGE (losartan)-[:TREATS {evidence: 'ARB therapy'}]->(hypertension)
MERGE (losartan)-[:TREATS {evidence: 'Diabetic nephropathy protection'}]->(diabetes)
MERGE (hydrochlorothiazide)-[:TREATS {evidence: 'Diuretic therapy'}]->(hypertension)
MERGE (simvastatin)-[:TREATS {evidence: 'Cholesterol lowering'}]->(highCholesterol)
MERGE (fluoxetine)-[:TREATS {evidence: 'SSRI therapy'}]->(depression)
MERGE (fluoxetine)-[:TREATS {evidence: 'Anxiolytic'}]->(anxiety)
MERGE (ciprofloxacin)-[:TREATS {evidence: 'Fluoroquinolone therapy'}]->(infection)

// ═══════════════════════════════════════════════════════════════
// RELATIONSHIPS: DRUG -[:CAUSES]-> SIDE EFFECT
// ═══════════════════════════════════════════════════════════════
MERGE (metformin)-[:CAUSES {frequency: 'Common'}]->(nausea)
MERGE (metformin)-[:CAUSES {frequency: 'Common'}]->(diarrhea)
MERGE (metformin)-[:CAUSES {frequency: 'Rare'}]->(lacticAcidosis)
MERGE (insulin)-[:CAUSES {frequency: 'Common'}]->(hypoglycemia)
MERGE (insulin)-[:CAUSES {frequency: 'Common'}]->(weightGain)
MERGE (aspirin)-[:CAUSES {frequency: 'Moderate'}]->(bleeding)
MERGE (aspirin)-[:CAUSES {frequency: 'Moderate'}]->(stomachUlcer)
MERGE (warfarin)-[:CAUSES {frequency: 'Common'}]->(bleeding)
MERGE (lisinopril)-[:CAUSES {frequency: 'Common'}]->(cough)
MERGE (lisinopril)-[:CAUSES {frequency: 'Moderate'}]->(dizziness)
MERGE (lisinopril)-[:CAUSES {frequency: 'Rare'}]->(kidneyDamage)
MERGE (atorvastatin)-[:CAUSES {frequency: 'Moderate'}]->(muscleWeakness)
MERGE (atorvastatin)-[:CAUSES {frequency: 'Rare'}]->(liverDamage)
MERGE (amlodipine)-[:CAUSES {frequency: 'Common'}]->(dizziness)
MERGE (amlodipine)-[:CAUSES {frequency: 'Moderate'}]->(fatigue)
MERGE (omeprazole)-[:CAUSES {frequency: 'Common'}]->(headache)
MERGE (omeprazole)-[:CAUSES {frequency: 'Moderate'}]->(nausea)
MERGE (sertraline)-[:CAUSES {frequency: 'Common'}]->(nausea)
MERGE (sertraline)-[:CAUSES {frequency: 'Common'}]->(insomnia)
MERGE (sertraline)-[:CAUSES {frequency: 'Moderate'}]->(dizziness)
MERGE (amoxicillin)-[:CAUSES {frequency: 'Common'}]->(diarrhea)
MERGE (amoxicillin)-[:CAUSES {frequency: 'Moderate'}]->(rash)
MERGE (ibuprofen)-[:CAUSES {frequency: 'Moderate'}]->(stomachUlcer)
MERGE (ibuprofen)-[:CAUSES {frequency: 'Rare'}]->(kidneyDamage)
MERGE (prednisone)-[:CAUSES {frequency: 'Common'}]->(weightGain)
MERGE (prednisone)-[:CAUSES {frequency: 'Common'}]->(insomnia)
MERGE (prednisone)-[:CAUSES {frequency: 'Moderate'}]->(muscleWeakness)
MERGE (clopidogrel)-[:CAUSES {frequency: 'Common'}]->(bleeding)
MERGE (gabapentin)-[:CAUSES {frequency: 'Common'}]->(drowsiness)
MERGE (gabapentin)-[:CAUSES {frequency: 'Common'}]->(dizziness)
MERGE (fluoxetine)-[:CAUSES {frequency: 'Common'}]->(insomnia)
MERGE (fluoxetine)-[:CAUSES {frequency: 'Common'}]->(nausea)
MERGE (ciprofloxacin)-[:CAUSES {frequency: 'Moderate'}]->(diarrhea)
MERGE (ciprofloxacin)-[:CAUSES {frequency: 'Common'}]->(nausea)
MERGE (simvastatin)-[:CAUSES {frequency: 'Moderate'}]->(muscleWeakness)
MERGE (hydrochlorothiazide)-[:CAUSES {frequency: 'Common'}]->(dizziness)
MERGE (hydrochlorothiazide)-[:CAUSES {frequency: 'Moderate'}]->(hypotension)
MERGE (losartan)-[:CAUSES {frequency: 'Common'}]->(dizziness)
MERGE (losartan)-[:CAUSES {frequency: 'Moderate'}]->(hypotension)

// ═══════════════════════════════════════════════════════════════
// RELATIONSHIPS: DRUG -[:INTERACTS_WITH]-> DRUG (with severity)
// ═══════════════════════════════════════════════════════════════
MERGE (warfarin)-[:INTERACTS_WITH {severity: 'Severe', mechanism: 'Increased bleeding risk due to additive anticoagulant effect', recommendation: 'Avoid combination or monitor INR closely'}]->(aspirin)
MERGE (warfarin)-[:INTERACTS_WITH {severity: 'Severe', mechanism: 'Clopidogrel enhances anticoagulant effect', recommendation: 'Use with extreme caution, monitor for bleeding'}]->(clopidogrel)
MERGE (warfarin)-[:INTERACTS_WITH {severity: 'Moderate', mechanism: 'NSAIDs increase bleeding risk with warfarin', recommendation: 'Monitor for bleeding signs'}]->(ibuprofen)
MERGE (metformin)-[:INTERACTS_WITH {severity: 'Moderate', mechanism: 'Additive hypoglycemic effect', recommendation: 'Monitor blood glucose levels'}]->(insulin)
MERGE (lisinopril)-[:INTERACTS_WITH {severity: 'Severe', mechanism: 'Hyperkalemia risk increased', recommendation: 'Monitor potassium levels'}]->(losartan)
MERGE (aspirin)-[:INTERACTS_WITH {severity: 'Moderate', mechanism: 'Additive GI bleeding risk', recommendation: 'Avoid long-term concurrent use'}]->(ibuprofen)
MERGE (sertraline)-[:INTERACTS_WITH {severity: 'Severe', mechanism: 'Risk of serotonin syndrome', recommendation: 'Do not combine SSRIs'}]->(fluoxetine)
MERGE (omeprazole)-[:INTERACTS_WITH {severity: 'Moderate', mechanism: 'Reduces absorption of clopidogrel active metabolite', recommendation: 'Consider alternative PPI'}]->(clopidogrel)
MERGE (simvastatin)-[:INTERACTS_WITH {severity: 'Moderate', mechanism: 'Increased risk of myopathy', recommendation: 'Do not exceed simvastatin 20mg with amlodipine'}]->(amlodipine)
MERGE (ciprofloxacin)-[:INTERACTS_WITH {severity: 'Severe', mechanism: 'Warfarin metabolism inhibited by ciprofloxacin', recommendation: 'Monitor INR when starting or stopping ciprofloxacin'}]->(warfarin)
MERGE (prednisone)-[:INTERACTS_WITH {severity: 'Moderate', mechanism: 'Both can cause GI irritation and bleeding', recommendation: 'Use with gastroprotection'}]->(aspirin)
MERGE (prednisone)-[:INTERACTS_WITH {severity: 'Moderate', mechanism: 'Corticosteroids can raise blood glucose, countering metformin', recommendation: 'Monitor glucose levels closely'}]->(metformin)
MERGE (fluoxetine)-[:INTERACTS_WITH {severity: 'Moderate', mechanism: 'Increased bleeding risk with NSAID', recommendation: 'Monitor for signs of bleeding'}]->(ibuprofen)
MERGE (gabapentin)-[:INTERACTS_WITH {severity: 'Mild', mechanism: 'Additive CNS depression when taken with antihistamines', recommendation: 'Caution with concurrent sedatives'}]->(sertraline)
MERGE (omeprazole)-[:INTERACTS_WITH {severity: 'Moderate', mechanism: 'May reduce levothyroxine absorption', recommendation: 'Take levothyroxine 4 hours before omeprazole'}]->(levothyroxine)

// ═══════════════════════════════════════════════════════════════
// CREATE INDEXES for performance
// ═══════════════════════════════════════════════════════════════
"""


INDEX_QUERIES = [
    "CREATE INDEX drug_name IF NOT EXISTS FOR (d:Drug) ON (d.name)",
    "CREATE INDEX condition_name IF NOT EXISTS FOR (c:Condition) ON (c.name)",
    "CREATE INDEX side_effect_name IF NOT EXISTS FOR (s:SideEffect) ON (s.name)",
]


def clear_graph(graph) -> None:
    """Remove all nodes and relationships from the graph."""
    logger.info("Clearing entire graph database...")
    graph.query("MATCH (n) DETACH DELETE n")
    logger.info("Graph cleared successfully.")


def seed_knowledge_graph(graph) -> dict:
    """
    Seed the Neo4j database with comprehensive medical knowledge.

    Returns:
        dict: Summary statistics of seeded data.
    """
    logger.info("Starting knowledge graph seeding...")

    # Clear existing data
    clear_graph(graph)

    # Seed main data
    graph.query(SEED_CYPHER)
    logger.info("Main data seeded.")

    # Create indexes
    for idx_query in INDEX_QUERIES:
        try:
            graph.query(idx_query)
        except Exception as e:
            logger.warning("Index creation note: %s", str(e))

    # Get statistics
    stats = {
        "drugs": graph.query("MATCH (d:Drug) RETURN count(d) AS c")[0]["c"],
        "conditions": graph.query("MATCH (c:Condition) RETURN count(c) AS c")[0]["c"],
        "side_effects": graph.query("MATCH (s:SideEffect) RETURN count(s) AS c")[0]["c"],
        "treats_relationships": graph.query(
            "MATCH ()-[r:TREATS]->() RETURN count(r) AS c"
        )[0]["c"],
        "interaction_relationships": graph.query(
            "MATCH ()-[r:INTERACTS_WITH]->() RETURN count(r) AS c"
        )[0]["c"],
        "causes_relationships": graph.query(
            "MATCH ()-[r:CAUSES]->() RETURN count(r) AS c"
        )[0]["c"],
    }

    logger.info("Knowledge graph seeded: %s", stats)

    # Refresh the schema so the LLM knows the new structure
    graph.refresh_schema()

    return stats
