"""
FastAPI Backend for NaviGraph-RAG

Production-ready API for maritime regulatory query system.
Deploy on Render.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import os
from dotenv import load_dotenv
import logging

# Import core modules
from src.query_engine import NaviGraphQueryEngine, QueryResponse as EngineResponse
from src.hybrid_retriever import RetrievalResult

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="NaviGraph-RAG API",
    description="AI-powered maritime regulatory compliance query system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://*.vercel.app",  # Vercel deployments
        os.getenv("FRONTEND_URL", "")
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class QueryRequest(BaseModel):
    """Request model for regulatory queries."""
    question: str = Field(..., description="Natural language question about ABS Rules")
    auto_translate: bool = Field(True, description="Auto-translate to Cypher query")
    
    class Config:
        schema_extra = {
            "example": {
                "question": "What inspection requirements apply to bulk carriers over 15 years old?",
                "auto_translate": True
            }
        }


class ContextItem(BaseModel):
    """Retrieved context item."""
    content: str
    source: str
    score: float
    retrieval_type: str


class QueryResponse(BaseModel):
    """Response model for queries."""
    answer: str
    cypher_query: Optional[str]
    contexts: List[ContextItem]
    confidence: float


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    graph_connected: bool


class InspectionRequirement(BaseModel):
    """Inspection requirement model."""
    vessel_name: str
    component_name: str
    inspection_type: str
    frequency: str
    rule_reference: str


# Global query engine instance
query_engine: Optional[Nav iGraphQueryEngine] = None


@app.on_event("startup")
async def startup_event():
    """Initialize the query engine on startup."""
    global query_engine
    
    try:
        query_engine = NaviGraphQueryEngine(
            graph_uri=os.getenv("NEO4J_URI", "bolt://localhost:7687"),
            graph_user=os.getenv("NEO4J_USER", "neo4j"),
            graph_password=os.getenv("NEO4J_PASSWORD", ""),
            llm_model=os.getenv("LLM_MODEL", "gpt-4")
        )
        logger.info("Query engine initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize query engine: {e}")
        query_engine = None


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources on shutdown."""
    global query_engine
    if query_engine:
        query_engine.close()


@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint."""
    return {
        "message": "NaviGraph-RAG API",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    graph_connected = query_engine is not None
    
    return HealthResponse(
        status="healthy" if graph_connected else "degraded",
        version="1.0.0",
        graph_connected=graph_connected
    )


@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process a natural language query about ABS Rules.
    
    Args:
        request: QueryRequest with question and options
        
    Returns:
        QueryResponse with answer and metadata
    """
    if not query_engine:
        raise HTTPException(
            status_code=503,
            detail="Query engine not initialized. Check Neo4j connection."
        )
    
    try:
        # Process query
        result = query_engine.query(
            question=request.question,
            auto_translate=request.auto_translate
        )
        
        # Convert to API response format
        contexts = [
            ContextItem(
                content=ctx.content,
                source=ctx.source,
                score=ctx.score,
                retrieval_type=ctx.retrieval_type
            )
            for ctx in result.retrieved_contexts
        ]
        
        return QueryResponse(
            answer=result.answer,
            cypher_query=result.cypher_query,
            contexts=contexts,
            confidence=result.confidence
        )
        
    except Exception as e:
        logger.error(f"Query processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/inspections", response_model=List[Dict])
async def get_inspection_requirements(
    vessel_type: Optional[str] = Query(None, description="Filter by vessel type"),
    min_age: Optional[int] = Query(None, description="Minimum vessel age"),
    component_type: Optional[str] = Query(None, description="Component type filter")
):
    """
    Get inspection requirements based on filters.
    
    Query Parameters:
        - vessel_type: Type of vessel (e.g., 'Bulk Carrier')
        - min_age: Minimum vessel age in years
        - component_type: Component type (e.g., 'hull_plating')
        
    Returns:
        List of inspection requirements
    """
    if not query_engine:
        raise HTTPException(
            status_code=503,
            detail="Query engine not initialized"
        )
    
    try:
        results = query_engine.retriever.graph_retriever.find_inspection_requirements(
            vessel_type=vessel_type,
            age_threshold=min_age,
            component_type=component_type
        )
        
        # Convert to dict format
        inspections = [result.metadata for result in results]
        return inspections
        
    except Exception as e:
        logger.error(f"Failed to retrieve inspections: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/examples", response_model=List[Dict[str, str]])
async def get_example_queries():
    """
    Get example queries to help users.
    
    Returns:
        List of example questions and descriptions
    """
    examples = [
        {
            "question": "What inspection requirements apply to bulk carriers over 15 years old?",
            "description": "Multi-hop query combining vessel age, type, and inspection rules"
        },
        {
            "question": "Which structural components require ultrasonic testing?",
            "description": "Query about specific inspection methods"
        },
        {
            "question": "What are the requirements for Group 3 plating thickness?",
            "description": "Specific rule reference query"
        },
        {
            "question": "How often should side shell plating be inspected on aging vessels?",
            "description": "Frequency query for specific components"
        }
    ]
    return examples


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=True
    )
