"""
Query Engine for NaviGraph-RAG

Natural language to Cypher query translation and response generation.
Integrates with LLM for intelligent query understanding and answer synthesis.
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
import logging
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage, SystemMessage
from hybrid_retriever import HybridRetriever, RetrievalResult

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class QueryResponse:
    """Response from the query engine."""
    answer: str
    cypher_query: Optional[str]
    retrieved_contexts: List[RetrievalResult]
    confidence: float


class NLToCypherTranslator:
    """
    Translates natural language queries to Cypher using LLM.
    """
    
    def __init__(self, model: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model, temperature=0)
        
        self.system_prompt = """You are an expert in Neo4j Cypher queries for maritime classification rules.

Graph Schema:
- Nodes: Vessel, Component, Inspection, RulePart
- Relationships: HAS_COMPONENT, REQUIRES_INSPECTION, APPLIES_TO, CROSS_REFERENCES

Vessel properties: vessel_name, imo_number, vessel_type, build_year, age, tonnage
Component properties: component_name, component_type, location, thickness_group
Inspection properties: inspection_type, frequency, method, severity_threshold
RulePart properties: part, title, content, reference

Generate ONLY the Cypher query without explanation."""
    
    def translate(self, natural_language_query: str) -> str:
        """
        Translate natural language to Cypher.
        
        Args:
            natural_language_query: User's question in natural language
            
        Returns:
            Cypher query string
        """
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"Generate Cypher query for: {natural_language_query}")
        ]
        
        response = self.llm(messages)
        cypher_query = response.content.strip()
        
        # Clean up the query (remove markdown code blocks if present)
        if cypher_query.startswith("```"):
            lines = cypher_query.split("\n")
            cypher_query = "\n".join(lines[1:-1])
        
        logger.info(f"Generated Cypher:\n{cypher_query}")
        return cypher_query


class AnswerSynthesizer:
    """
    Synthesizes final answers from retrieved contexts.
    """
    
    def __init__(self, model: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model, temperature=0.3)
        
        self.answer_template = ChatPromptTemplate.from_messages([
            ("system", """You are an ABS Technical Assistant specialized in maritime classification rules.

Your role:
- Provide accurate, safety-critical information about vessel inspections and regulations
- Always cite the specific ABS Rule references
- Be precise about inspection requirements and frequencies
- If information is uncertain, state it clearly

Answer based ONLY on the provided context."""),
            ("user", """Question: {question}

Context from Knowledge Graph:
{context}

Provide a detailed, professional answer with specific rule references.""")
        ])
    
    def synthesize(
        self, 
        question: str, 
        contexts: List[RetrievalResult]
    ) -> str:
        """
        Generate final answer from retrieved contexts.
        
        Args:
            question: Original user question
            contexts: Retrieved contexts from hybrid retrieval
            
        Returns:
            Synthesized answer
        """
        # Format contexts
        context_str = "\n\n".join([
            f"[Source: {ctx.source}]\n{ctx.content}"
            for ctx in contexts
        ])
        
        # Generate answer
        messages = self.answer_template.format_messages(
            question=question,
            context=context_str
        )
        
        response = self.llm(messages)
        return response.content


class NaviGraphQueryEngine:
    """
    Main query engine orchestrating NL translation, retrieval, and answer synthesis.
    """
    
    def __init__(
        self,
        graph_uri: str,
        graph_user: str,
        graph_password: str,
        llm_model: str = "gpt-4"
    ):
        self.translator = NLToCypherTranslator(model=llm_model)
        self.retriever = HybridRetriever(graph_uri, graph_user, graph_password)
        self.synthesizer = AnswerSynthesizer(model=llm_model)
    
    def close(self):
        self.retriever.close()
    
    def query(
        self, 
        question: str,
        auto_translate: bool = True
    ) -> QueryResponse:
        """
        Process a natural language query end-to-end.
        
        Args:
            question: User's question
            auto_translate: Whether to auto-translate to Cypher
            
        Returns:
            QueryResponse with answer and metadata
        """
        logger.info(f"Processing query: {question}")
        
        # Translate to Cypher if needed
        cypher_query = None
        if auto_translate:
            try:
                cypher_query = self.translator.translate(question)
            except Exception as e:
                logger.warning(f"Cypher translation failed: {e}")
        
        # Retrieve contexts
        contexts = self.retriever.retrieve(
            query=question,
            use_graph=cypher_query is not None,
            use_vector=True,
            graph_query=cypher_query
        )
        
        if not contexts:
            return QueryResponse(
                answer="I couldn't find relevant information in the ABS Rules database for your query.",
                cypher_query=cypher_query,
                retrieved_contexts=[],
                confidence=0.0
            )
        
        # Synthesize answer
        answer = self.synthesizer.synthesize(question, contexts)
        
        # Calculate confidence based on retrieval quality
        confidence = min(1.0, len(contexts) / 5.0)
        
        return QueryResponse(
            answer=answer,
            cypher_query=cypher_query,
            retrieved_contexts=contexts,
            confidence=confidence
        )


def demo_query_engine():
    """
    Demonstrate the complete query engine.
    """
    engine = NaviGraphQueryEngine(
        graph_uri="bolt://localhost:7687",
        graph_user="neo4j",
        graph_password="your_password"
    )
    
    try:
        # Example questions
        questions = [
            "What inspection requirements apply to bulk carriers over 15 years old?",
            "Which structural components require ultrasonic testing?",
            "What are the requirements for Group 3 plating thickness on side shells?"
        ]
        
        for question in questions:
            logger.info(f"\n{'='*60}")
            logger.info(f"QUESTION: {question}")
            logger.info('='*60)
            
            response = engine.query(question)
            
            logger.info(f"\nGenerated Cypher:\n{response.cypher_query}\n")
            logger.info(f"Retrieved {len(response.retrieved_contexts)} contexts")
            logger.info(f"Confidence: {response.confidence:.2f}\n")
            logger.info(f"ANSWER:\n{response.answer}\n")
    
    finally:
        engine.close()


if __name__ == "__main__":
    demo_query_engine()
