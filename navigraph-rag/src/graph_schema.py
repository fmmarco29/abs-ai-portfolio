"""
Knowledge Graph Schema for ABS Maritime Rules and Regulations

This module defines the Neo4j graph schema for representing:
- ABS Rules (hierarchical structure: Parts, Sections, Clauses)
- Vessel entities and their attributes
- Inspection requirements and their dependencies
- Cross-references between regulatory nodes
"""

from dataclasses import dataclass
from typing import List, Optional, Dict
from enum import Enum


class NodeType(Enum):
    """Enumeration of node types in the maritime knowledge graph."""
    RULE_PART = "RulePart"
    RULE_SECTION = "RuleSection"
    RULE_CLAUSE = "RuleClause"
    VESSEL = "Vessel"
    COMPONENT = "Component"
    INSPECTION = "Inspection"
    MATERIAL = "Material"
    TEST_METHOD = "TestMethod"


class RelationType(Enum):
    """Enumeration of relationship types."""
    CONTAINS = "CONTAINS"
    APPLIES_TO = "APPLIES_TO"
    REQUIRES = "REQUIRES"
    CROSS_REFERENCES = "CROSS_REFERENCES"
    DEPENDS_ON = "DEPENDS_ON"
    INSPECTED_BY = "INSPECTED_BY"


@dataclass
class GraphNode:
    """Base class for graph nodes."""
    node_id: str
    node_type: NodeType
    properties: Dict[str, any]


@dataclass
class RuleNode(GraphNode):
    """Represents an ABS Rule node (Part, Section, or Clause)."""
    title: str
    content: str
    reference: str  # e.g., "Part 3, Section 2, Clause 1.5"
    effective_date: Optional[str] = None


@dataclass
class VesselNode(GraphNode):
    """Represents a vessel entity."""
    vessel_name: str
    imo_number: str
    vessel_type: str
    build_year: int
    tonnage: float
    flag_state: str


@dataclass
class ComponentNode(GraphNode):
    """Represents a structural or mechanical component."""
    component_name: str
    component_type: str  # e.g., "hull_plating", "main_engine"
    location: Optional[str] = None


@dataclass
class InspectionNode(GraphNode):
    """Represents an inspection requirement."""
    inspection_type: str
    frequency: str
    severity_threshold: Optional[float] = None


class GraphSchema:
    """
    Manages the Neo4j graph schema for maritime knowledge graph.
    """
    
    @staticmethod
    def get_cypher_schema_creation() -> List[str]:
        """
        Returns Cypher queries to create the graph schema constraints and indexes.
        
        Returns:
            List of Cypher query strings
        """
        queries = [
            # Constraints for unique identifiers
            "CREATE CONSTRAINT rule_part_id IF NOT EXISTS FOR (n:RulePart) REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT rule_section_id IF NOT EXISTS FOR (n:RuleSection) REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT vessel_imo IF NOT EXISTS FOR (n:Vessel) REQUIRE n.imo_number IS UNIQUE",
            "CREATE CONSTRAINT component_id IF NOT EXISTS FOR (n:Component) REQUIRE n.id IS UNIQUE",
            
            # Indexes for common queries
            "CREATE INDEX rule_reference IF NOT EXISTS FOR (n:RulePart) ON (n.reference)",
            "CREATE INDEX vessel_type IF NOT EXISTS FOR (n:Vessel) ON (n.vessel_type)",
            "CREATE INDEX component_type IF NOT EXISTS FOR (n:Component) ON (n.component_type)",
            "CREATE INDEX inspection_type IF NOT EXISTS FOR (n:Inspection) ON (n.inspection_type)",
        ]
        return queries
    
    @staticmethod
    def get_example_graph_structure() -> Dict[str, List[str]]:
        """
        Returns example Cypher queries showing the graph structure.
        
        Returns:
            Dictionary mapping description to Cypher query
        """
        examples = {
            "Create Rule Hierarchy": [
                """
                CREATE (p:RulePart {
                    id: 'part_3',
                    reference: 'Part 3',
                    title: 'Hull Construction and Equipment',
                    content: 'Requirements for hull structural design and construction'
                })
                CREATE (s:RuleSection {
                    id: 'part_3_sec_2',
                    reference: 'Part 3, Section 2',
                    title: 'Structural Design Principles',
                    content: 'General principles for structural design'
                })
                CREATE (p)-[:CONTAINS]->(s)
                """
            ],
            "Vessel with Inspection Requirements": [
                """
                CREATE (v:Vessel {
                    imo_number: '9876543',
                    vessel_name: 'MV Atlantic Star',
                    vessel_type: 'Bulk Carrier',
                    build_year: 2005,
                    tonnage: 75000,
                    flag_state: 'Liberia'
                })
                CREATE (c:Component {
                    id: 'sideshell_port',
                    component_name: 'Port Side Shell Plating',
                    component_type: 'hull_plating',
                    location: 'Port Side, Frame 50-100'
                })
                CREATE (i:Inspection {
                    id: 'ut_sideshell',
                    inspection_type: 'Ultrasonic Thickness',
                    frequency: 'Annual (15+ years)',
                    severity_threshold: 0.85
                })
                CREATE (v)-[:HAS_COMPONENT]->(c)
                CREATE (c)-[:REQUIRES_INSPECTION]->(i)
                """
            ],
            "Multi-hop Query Pattern": [
                """
                // Find inspection requirements for 20-year-old bulk carriers
                MATCH (v:Vessel {vessel_type: 'Bulk Carrier'})
                WHERE v.build_year <= 2006
                MATCH (v)-[:HAS_COMPONENT]->(c:Component)
                MATCH (c)-[:REQUIRES_INSPECTION]->(i:Inspection)
                MATCH (r:RulePart)-[:APPLIES_TO]->(c)
                RETURN v.vessel_name, c.component_name, i.inspection_type, r.reference
                """
            ]
        }
        return examples


if __name__ == "__main__":
    schema = GraphSchema()
    print("=== Neo4j Schema Creation Queries ===\n")
    for query in schema.get_cypher_schema_creation():
        print(query)
        print()
    
    print("\n=== Example Graph Structures ===\n")
    for desc, queries in schema.get_example_graph_structure().items():
        print(f"## {desc}")
        for query in queries:
            print(query)
        print()
