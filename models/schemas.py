"""
Pydantic Data Models
====================
Defines typed schemas for drugs, conditions, side effects,
and query results used throughout the application.
"""

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class SeverityLevel(str, Enum):
    """Drug interaction severity classification."""
    MILD = "Mild"
    MODERATE = "Moderate"
    SEVERE = "Severe"
    CONTRAINDICATED = "Contraindicated"


class Drug(BaseModel):
    """Represents a pharmaceutical drug."""
    name: str = Field(..., description="Drug name")
    category: str = Field(default="General", description="Drug category/class")
    description: Optional[str] = Field(None, description="Brief description")


class Condition(BaseModel):
    """Represents a medical condition."""
    name: str = Field(..., description="Condition name")
    category: str = Field(default="General", description="Condition category")


class SideEffect(BaseModel):
    """Represents a drug side effect."""
    name: str = Field(..., description="Side effect name")
    severity: SeverityLevel = Field(default=SeverityLevel.MILD)


class DrugInteraction(BaseModel):
    """Represents an interaction between two drugs."""
    drug_a: str
    drug_b: str
    severity: SeverityLevel
    description: str = ""


class QueryResult(BaseModel):
    """Structured result from a graph query."""
    query: str
    cypher_generated: str = ""
    raw_result: Optional[list] = None
    formatted_answer: str = ""
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    sources: list[str] = Field(default_factory=list)
    is_hallucination: bool = False
