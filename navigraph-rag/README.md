# NaviGraph-RAG: Inspection & Compliance Knowledge Graph

## Overview
NaviGraph-RAG is a specialized Retrieval-Augmented Generation (RAG) architecture designed to handle the complex, multi-hop reasoning requirements of maritime classification rules. Unlike traditional vector-based RAG, NaviGraph-RAG leverages a knowledge graph to map relationships between vessel attributes, regulatory requirements, and historical inspection data.

## The Challenge: Multi-Hop Reasoning
In a world-leading classification society like ABS, rules are rarely isolated. An inspection requirement for a structural member might depend on:
1. Vessel Age (Life Cycle stage)
2. Tonnage and Dimensions
3. Type of Cargo/Operation
4. Previous survey findings (Condition-based monitoring)
5. Interconnected amendments across different Parts of the ABS Rules.

Standard RAG often fails to retrieve the full context when information is spread across multiple documents.

## Architectural Solution
This project implements a "Graph+Vector" hybrid approach:
- **Nodes:** Vessels, Rules, Sections, Components, Materials, Inspection Techniques.
- **Relationships:** `APPLIES_TO`, `CROSS_REFERENCES`, `REQUIRES_TESTING`, `MANDATED_BY`.
- **Query Engine:** Hybrid search using Neo4j (Cypher) for structural relationships and Pinecone/Chroma for semantic similarity.

## Tech Stack
- **Graph Database:** Neo4j
- **Orchestration:** LlamaIndex / LangGraph
- **LLM:** Azure OpenAI (GPT-4o)
- **Natural Language to Cypher:** Custom prompt templates for precise rule translation.

## Example Use Case
**Query:** "Based on ABS Rules, what are the NDT requirements for side-shell plating on a 20-year-old bulk carrier?"
**Graph Path:** `[Vessel:Bulk Carrier] -> [Age: >15y] -> [Rule: Part 7] -> [Component: Side Shell] -> [Method: Ultrasonic Testing]`

---
*Developed as a proof-of-concept for the AI Solution Architect role at ABS.*
