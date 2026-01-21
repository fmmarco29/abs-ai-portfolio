"""
Graph Builder for ABS Rules Knowledge Graph

This module ingests ABS Rules and Regulations documents and constructs
a Neo4j knowledge graph with proper hierarchical relationships and cross-references.
"""

import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from neo4j import GraphDatabase
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class RuleDocument:
    """Represents a parsed ABS Rule document."""
    part: str
    section: Optional[str]
    title: str
    content: str
    reference: str
    cross_references: List[str]


class ABSRuleParser:
    """
    Parser for ABS Rules documents.
    Extracts hierarchical structure and cross-references.
    """
    
    def __init__(self):
        self.part_pattern = re.compile(r"^Part\s+(\d+)[:\s]+(.+)$", re.MULTILINE)
        self.section_pattern = re.compile(r"^Section\s+(\d+)[:\s]+(.+)$", re.MULTILINE)
        self.clause_pattern = re.compile(r"^(\d+\.\d+)\s+(.+)$", re.MULTILINE)
        self.reference_pattern = re.compile(r"(?:Part\s+\d+|Section\s+\d+|Clause\s+\d+\.\d+)")
    
    def parse_document(self, text: str) -> List[RuleDocument]:
        """
        Parse ABS Rules text into structured documents.
        
        Args:
            text: Raw text of ABS Rules document
            
        Returns:
            List of RuleDocument objects
        """
        documents = []
        
        # Split by Parts
        parts = self.part_pattern.split(text)
        
        for i in range(1, len(parts), 3):
            if i + 1 < len(parts):
                part_num = parts[i]
                part_title = parts[i + 1].strip()
                part_content = parts[i + 2] if i + 2 < len(parts) else ""
                
                # Extract cross-references
                cross_refs = self.reference_pattern.findall(part_content)
                
                doc = RuleDocument(
                    part=part_num,
                    section=None,
                    title=part_title,
                    content=part_content[:500],  # First 500 chars
                    reference=f"Part {part_num}",
                    cross_references=list(set(cross_refs))
                )
                documents.append(doc)
        
        return documents


class Neo4jGraphBuilder:
    """
    Builds the ABS Rules knowledge graph in Neo4j.
    """
    
    def __init__(self, uri: str, user: str, password: str):
        """
        Initialize Neo4j connection.
        
        Args:
            uri: Neo4j database URI (e.g., "bolt://localhost:7687")
            user: Database username
            password: Database password
        """
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        logger.info(f"Connected to Neo4j at {uri}")
    
    def close(self):
        """Close the database connection."""
        self.driver.close()
    
    def create_schema(self):
        """Create graph schema with constraints and indexes."""
        from graph_schema import GraphSchema
        
        with self.driver.session() as session:
            schema_queries = GraphSchema.get_cypher_schema_creation()
            for query in schema_queries:
                try:
                    session.run(query)
                    logger.info(f"Executed: {query[:50]}...")
                except Exception as e:
                    logger.warning(f"Schema query failed (may already exist): {e}")
    
    def ingest_rule_document(self, doc: RuleDocument):
        """
        Ingest a single RuleDocument into the graph.
        
        Args:
            doc: RuleDocument to ingest
        """
        with self.driver.session() as session:
            # Create the rule node
            query = """
            MERGE (r:RulePart {id: $doc_id})
            SET r.part = $part,
                r.title = $title,
                r.content = $content,
                r.reference = $reference
            RETURN r
            """
            
            session.run(
                query,
                doc_id=f"part_{doc.part}",
                part=doc.part,
                title=doc.title,
                content=doc.content,
                reference=doc.reference
            )
            
            # Create cross-reference relationships
            for ref in doc.cross_references:
                if ref != doc.reference:
                    cross_ref_query = """
                    MATCH (source:RulePart {reference: $source_ref})
                    MATCH (target:RulePart {reference: $target_ref})
                    MERGE (source)-[:CROSS_REFERENCES]->(target)
                    """
                    try:
                        session.run(
                            cross_ref_query,
                            source_ref=doc.reference,
                            target_ref=ref
                        )
                    except Exception as e:
                        logger.debug(f"Cross-reference creation skipped: {e}")
            
            logger.info(f"Ingested: {doc.reference} - {doc.title}")
    
    def create_sample_vessel_data(self):
        """
        Create sample vessel and component data for demonstration.
        """
        with self.driver.session() as session:
            query = """
            // Create sample vessel
            MERGE (v:Vessel {imo_number: '9876543'})
            SET v.vessel_name = 'MV Atlantic Star',
                v.vessel_type = 'Bulk Carrier',
                v.build_year = 2004,
                v.tonnage = 75000,
                v.flag_state = 'Liberia',
                v.age = 2026 - v.build_year
            
            // Create components
            MERGE (c1:Component {id: 'sideshell_port'})
            SET c1.component_name = 'Port Side Shell Plating',
                c1.component_type = 'hull_plating',
                c1.location = 'Port Side, Frame 50-100',
                c1.thickness_group = 'Group 3'
            
            MERGE (c2:Component {id: 'deck_main'})
            SET c2.component_name = 'Main Deck Plating',
                c2.component_type = 'deck_plating',
                c2.location = 'Main Deck'
            
            // Create inspection requirements
            MERGE (i1:Inspection {id: 'ut_thickness'})
            SET i1.inspection_type = 'Ultrasonic Thickness Measurement',
                i1.frequency = 'Annual for vessels >15 years',
                i1.method = 'UT',
                i1.severity_threshold = 0.85
            
            MERGE (i2:Inspection {id: 'visual_corrosion'})
            SET i2.inspection_type = 'Visual Inspection for Corrosion',
                i2.frequency = 'Every Survey',
                i2.method = 'Visual'
            
            // Create relationships
            MERGE (v)-[:HAS_COMPONENT]->(c1)
            MERGE (v)-[:HAS_COMPONENT]->(c2)
            MERGE (c1)-[:REQUIRES_INSPECTION]->(i1)
            MERGE (c1)-[:REQUIRES_INSPECTION]->(i2)
            MERGE (c2)-[:REQUIRES_INSPECTION]->(i2)
            
            // Link to rules
            MATCH (r:RulePart {part: '3'})
            MERGE (r)-[:APPLIES_TO]->(c1)
            MERGE (r)-[:APPLIES_TO]->(c2)
            
            RETURN v, c1, c2, i1, i2
            """
            
            result = session.run(query)
            logger.info("Created sample vessel and component data")
    
    def get_graph_statistics(self) -> Dict[str, int]:
        """
        Get statistics about the knowledge graph.
        
        Returns:
            Dictionary with node and relationship counts
        """
        with self.driver.session() as session:
            stats = {}
            
            # Count nodes by type
            for node_type in ['RulePart', 'Vessel', 'Component', 'Inspection']:
                result = session.run(f"MATCH (n:{node_type}) RETURN count(n) as count")
                stats[node_type] = result.single()['count']
            
            # Count relationships
            result = session.run("MATCH ()-[r]->() RETURN count(r) as count")
            stats['Total_Relationships'] = result.single()['count']
            
            return stats


def build_demo_graph():
    """
    Build a demonstration knowledge graph with sample ABS Rules.
    """
    # Sample ABS Rules text
    sample_rules = """
Part 3: Hull Construction and Equipment
The hull structure is to be designed for the loads specified in this Part. 
Scantlings are to be determined based on ultimate strength and fatigue criteria.
Reference to Section 2 for structural design principles.

Part 5: Marine Engineering
Requirements for machinery installations and systems.
See Part 3 for hull interface requirements.

Part 7: Surveys After Construction
Survey requirements including visual inspection and ultrasonic testing.
Cross-reference to Part 3, Section 2 for structural criteria.
    """
    
    # Initialize components
    parser = ABSRuleParser()
    documents = parser.parse_document(sample_rules)
    
    # Connect to Neo4j (update credentials as needed)
    builder = Neo4jGraphBuilder(
        uri="bolt://localhost:7687",
        user="neo4j",
        password="your_password"  # Change in production
    )
    
    try:
        # Create schema
        logger.info("Creating graph schema...")
        builder.create_schema()
        
        # Ingest documents
        logger.info("Ingesting rule documents...")
        for doc in documents:
            builder.ingest_rule_document(doc)
        
        # Add sample vessel data
        logger.info("Creating sample vessel data...")
        builder.create_sample_vessel_data()
        
        # Show statistics
        stats = builder.get_graph_statistics()
        logger.info("Graph Statistics:")
        for key, value in stats.items():
            logger.info(f"  {key}: {value}")
        
    finally:
        builder.close()


if __name__ == "__main__":
    build_demo_graph()
