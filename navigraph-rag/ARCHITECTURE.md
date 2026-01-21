# Architecture Decision Records (ADR) - NaviGraph-RAG

## ADR-001: Graph Database vs. Pure Vector Search

**Date**: 2026-01-21  
**Status**: Accepted  
**Context**: ABS Rules contain highly interconnected regulatory requirements with explicit cross-references, version dependencies, and hierarchical structures.

### Decision
Use **Neo4j Graph Database + Vector Embeddings (Hybrid RAG)** instead of pure vector search (Pinecone/Chroma only).

### Rationale

**Why Graph Database**:
1. **Explicit Relationships**: ABS Rules explicitly reference other sections (e.g., "See Part 3, Section 2.5"). Graph databases model these as first-class entities.
2. **Multi-Hop Reasoning**: Queries like "What inspections apply to 20-year-old bulk carriers?" require traversing: `Vessel -> Age -> Component -> Inspection -> Rule`.
3. **Versioning & Amendments**: Rules change over time. Graph relationships can model "SUPERSEDES" and "AMENDED_BY" edges.
4. **Audit Trail**: Classification societies need full traceability. Graph queries return the complete reasoning path.

**Why NOT Pure Vector**:
- Vector similarity doesn't capture structural dependencies
- Cannot answer "which rule mandates this inspection?" with citations
- Hallucination risk when relationships are inferred vs. explicit

**Trade-offs**:
| Aspect | Graph + Vector | Pure Vector |
|--------|----------------|-------------|
| Cost | Higher (Neo4j Aura ~$65/mo) | Lower (Pinecone ~$30/mo) |
| Query Complexity | Can handle multi-hop | Limited to similarity |
| Maintenance | Requires schema updates | Simpler |
| Accuracy | 95%+ (explicit links) | 70-85% (inferred) |

### Consequences
- **Positive**: Zero hallucinations on rule citations, full audit trail, supports complex queries
- **Negative**: Higher infrastructure cost, requires graph expertise
- **Mitigation**: Use managed Neo4j Aura, document Cypher patterns in codebase

### Alternative Considered
**Knowledge Graph Embeddings (KGE)**: Combine graph structure into vector space.
- **Rejected**: Requires extensive training, less interpretable than explicit Cypher queries

---

## ADR-002: LLM for Cypher Generation vs. Fixed Templates

**Date**: 2026-01-21  
**Status**: Accepted  

### Decision
Use **GPT-4 for Natural Language → Cypher translation** instead of hard-coded query templates.

### Rationale
**Business Need**: ABS surveyors are domain experts, not database experts. They need to ask questions in natural language.

**Why LLM**:
- Handles variations: "bulk carriers over 15 years" vs "aging bulk vessels"
- Adapts to schema changes without code updates
- Supports follow-up questions ("and what about tankers?")

**Risk Mitigation**:
- Cypher injection protection via parameterized queries
- Query validation layer before execution
- Fallback to vector search if Cypher generation fails

**Cost**:
- ~$0.03 per query (GPT-4)
- Acceptable for enterprise use case (ABS can charge for service)

---

## ADR-003: Deployment Architecture

**Date**: 2026-01-21  
**Status**: Accepted  

### Decision
Deploy as **stateless microservices** on Vercel (frontend) + Render (backend) with Neo4j Aura.

### Why This Architecture
1. **Separation of Concerns**: Frontend (presentation) completely decoupled from backend (business logic)
2. **Scalability**: Stateless backend can auto-scale on Render
3. **Security**: API keys never exposed to frontend
4. **CI/CD**: GitHub → Vercel/Render auto-deployment

### Enterprise Migration Path
For ABS production deployment:
```
Vercel → Azure Static Web Apps
Render → Azure Container Apps / AKS
Neo4j Aura → Azure Cosmos DB (Gremlin API) or self-hosted Neo4j
```

**Estimated Production Cost** (Azure):
- Frontend: $50/mo (Static Web Apps)
- Backend: $200/mo (Container Apps, 2 instances)
- Database: $300/mo (Cosmos DB or Neo4j Enterprise)
- **Total**: ~$550/mo for production-grade service

---

## ADR-004: Security & Compliance

**Date**: 2026-01-21  
**Status**: Accepted  

### Decision
Implement **Role-Based Access Control (RBAC)** and **audit logging** from day one.

### Why
- ABS handles sensitive vessel data (IMO requirements)
- Classification decisions have legal implications
- Must demonstrate compliance with data sovereignty laws

### Implementation
- JWT-based authentication
- Redis for session management
- All Cypher queries logged with user ID + timestamp
- Encryption at rest (Neo4j) and in transit (TLS)

### Compliance Mapping
- **GDPR**: No PII stored (vessel data pseudonymized by IMO number)
- **ISO 27001**: Audit trails, access controls
- **ABS Internal**: Aligns with existing data governance policies

---

**Author**: Fernando Marco  
**Role**: AI Solution Architect  
**Context**: Pre-sales architecture for ABS AI Center of Excellence
