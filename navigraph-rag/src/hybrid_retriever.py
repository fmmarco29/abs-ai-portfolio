"""
Hybrid Retrieval Engine for NaviGraph-RAG

Combines graph-based retrieval (Neo4j Cypher) with vector similarity search
to answer complex multi-hop queries about maritime regulations.
"""

from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
import logging
from neo4j import GraphDatabase
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.schema import Document

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class RetrievalResult:
    """Result from hybrid retrieval."""
    content: str
    source: str
    score: float
    retrieval_type: str  # 'graph' or 'vector'
    metadata: Dict


class GraphRetriever:
    """
    Retrieves information from the Neo4j knowledge graph using Cypher queries.
    """
    
    def __init__(self, uri: str, user: str, password: str):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
    
    def close(self):
        self.driver.close()
    
    def retrieve_by_cypher(self, cypher_query: str) -> List[RetrievalResult]:
        """
        Execute a Cypher query and return results.
        
        Args:
            cypher_query: Cypher query string
            
        Returns:
            List of RetrievalResult objects
        """
        results = []
        
        with self.driver.session() as session:
            try:
                records = session.run(cypher_query)
                
                for record in records:
                    # Convert record to result
                    content = str(dict(record))
                    result = RetrievalResult(
                        content=content,
                        source="Neo4j Graph",
                        score=1.0,  # Graph results are exact matches
                        retrieval_type="graph",
                        metadata=dict(record)
                    )
                    results.append(result)
                    
            except Exception as e:
                logger.error(f"Cypher query failed: {e}")
        
        return results
    
    def find_inspection_requirements(
        self, 
        vessel_type: Optional[str] = None,
        age_threshold: Optional[int] = None,
        component_type: Optional[str] = None
    ) -> List[RetrievalResult]:
        """
        Find inspection requirements based on vessel and component criteria.
        
        Args:
            vessel_type: Type of vessel (e.g., 'Bulk Carrier')
            age_threshold: Minimum vessel age
            component_type: Component type filter
            
        Returns:
            List of inspection requirements
        """
        query_parts = ["MATCH (v:Vessel)"]
        where_clauses = []
        
        if vessel_type:
            where_clauses.append(f"v.vessel_type = '{vessel_type}'")
        if age_threshold:
            where_clauses.append(f"v.age >= {age_threshold}")
        
        query_parts.append("MATCH (v)-[:HAS_COMPONENT]->(c:Component)")
        
        if component_type:
            where_clauses.append(f"c.component_type = '{component_type}'")
        
        query_parts.append("MATCH (c)-[:REQUIRES_INSPECTION]->(i:Inspection)")
        query_parts.append("MATCH (r:RulePart)-[:APPLIES_TO]->(c)")
        
        if where_clauses:
            query_parts.insert(1, "WHERE " + " AND ".join(where_clauses))
        
        query_parts.append("""
            RETURN v.vessel_name as vessel,
                   c.component_name as component,
                   i.inspection_type as inspection,
                   i.frequency as frequency,
                   r.reference as rule_reference,
                   r.title as rule_title
        """)
        
        cypher_query = "\n".join(query_parts)
        logger.info(f"Executing query:\n{cypher_query}")
        
        return self.retrieve_by_cypher(cypher_query)


class VectorRetriever:
    """
    Retrieves information using vector similarity search.
    """
    
    def __init__(self, embeddings_model: str = "text-embedding-3-small"):
        self.embeddings = OpenAIEmbeddings(model=embeddings_model)
        self.vectorstore: Optional[Chroma] = None
    
    def build_vectorstore(self, documents: List[Document], persist_directory: str = "./chroma_db"):
        """
        Build or load the vector store.
        
        Args:
            documents: List of LangChain Document objects
            persist_directory: Directory to persist the vector store
        """
        self.vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=self.embeddings,
            persist_directory=persist_directory
        )
        logger.info(f"Built vector store with {len(documents)} documents")
    
    def retrieve_similar(self, query: str, k: int = 5) -> List[RetrievalResult]:
        """
        Retrieve documents similar to the query.
        
        Args:
            query: Query string
            k: Number of results to return
            
        Returns:
            List of RetrievalResult objects
        """
        if not self.vectorstore:
            raise ValueError("Vector store not initialized. Call build_vectorstore first.")
        
        docs_with_scores = self.vectorstore.similarity_search_with_score(query, k=k)
        
        results = []
        for doc, score in docs_with_scores:
            result = RetrievalResult(
                content=doc.page_content,
                source=doc.metadata.get('source', 'Vector DB'),
                score=float(score),
                retrieval_type="vector",
                metadata=doc.metadata
            )
            results.append(result)
        
        return results


class HybridRetriever:
    """
    Combines graph and vector retrieval for optimal results.
    """
    
    def __init__(
        self, 
        graph_uri: str,
        graph_user: str,
        graph_password: str,
        embeddings_model: str = "text-embedding-3-small"
    ):
        self.graph_retriever = GraphRetriever(graph_uri, graph_user, graph_password)
        self.vector_retriever = VectorRetriever(embeddings_model)
    
    def close(self):
        self.graph_retriever.close()
    
    def retrieve(
        self, 
        query: str,
        use_graph: bool = True,
        use_vector: bool = True,
        graph_query: Optional[str] = None
    ) -> List[RetrievalResult]:
        """
        Perform hybrid retrieval.
        
        Args:
            query: Natural language query
            use_graph: Whether to use graph retrieval
            use_vector: Whether to use vector retrieval
            graph_query: Optional pre-constructed Cypher query
            
        Returns:
            Combined and ranked results
        """
        all_results = []
        
        # Graph retrieval
        if use_graph and graph_query:
            graph_results = self.graph_retriever.retrieve_by_cypher(graph_query)
            all_results.extend(graph_results)
            logger.info(f"Graph retrieval: {len(graph_results)} results")
        
        # Vector retrieval
        if use_vector:
            vector_results = self.vector_retriever.retrieve_similar(query, k=5)
            all_results.extend(vector_results)
            logger.info(f"Vector retrieval: {len(vector_results)} results")
        
        # Rank results (graph results get priority)
        ranked_results = sorted(
            all_results,
            key=lambda x: (x.retrieval_type == 'graph', x.score),
            reverse=True
        )
        
        return ranked_results[:10]  # Top 10 results


def demo_hybrid_retrieval():
    """
    Demonstrate hybrid retrieval capabilities.
    """
    # Initialize hybrid retriever
    retriever = HybridRetriever(
        graph_uri="bolt://localhost:7687",
        graph_user="neo4j",
        graph_password="your_password"
    )
    
    try:
        # Example query: Multi-hop reasoning
        query = "What inspection requirements apply to side shell plating on bulk carriers over 15 years old?"
        
        # Construct targeted Cypher query
        cypher_query = """
        MATCH (v:Vessel {vessel_type: 'Bulk Carrier'})
        WHERE v.age >= 15
        MATCH (v)-[:HAS_COMPONENT]->(c:Component {component_type: 'hull_plating'})
        MATCH (c)-[:REQUIRES_INSPECTION]->(i:Inspection)
        MATCH (r:RulePart)-[:APPLIES_TO]->(c)
        RETURN v.vessel_name, c.component_name, c.thickness_group,
               i.inspection_type, i.frequency, r.reference
        """
        
        # Perform hybrid retrieval
        results = retriever.retrieve(
            query=query,
            use_graph=True,
            use_vector=False,  # For this demo, focus on graph
            graph_query=cypher_query
        )
        
        logger.info("\n=== Hybrid Retrieval Results ===")
        for idx, result in enumerate(results, 1):
            logger.info(f"\nResult {idx} ({result.retrieval_type}):")
            logger.info(f"  Source: {result.source}")
            logger.info(f"  Score: {result.score}")
            logger.info(f"  Content: {result.content[:200]}...")
        
    finally:
        retriever.close()


if __name__ == "__main__":
    demo_hybrid_retrieval()
