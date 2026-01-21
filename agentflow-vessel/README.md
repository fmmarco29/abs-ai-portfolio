# AgentFlow-Vessel: Multi-Agent Lifecycle Compliance

## Overview
AgentFlow-Vessel is a multi-agent orchestration framework designed to automate and streamline the maritime certification lifecycle. In a premier classification society like ABS, the certification of a complex offshore asset or vessel involves multiple specialized disciplines working in parallel. This project demonstrates how AI agents can collaborate to ensure 100% compliance with zero manual oversight.

## The Multi-Agent Architecture
Traditional linear processing fails to capture the iterative and cross-disciplinary nature of maritime engineering. AgentFlow uses a graph-based orchestration (via LangGraph) to manage specialized agents:

1. **The Structural Agent:** Analyzes hull integrity against "ABS Rules for Building and Classing Steel Vessels."
2. **The Machinery Agent:** Verifies engine and propulsion system compliance.
3. **The Regulatory Agent:** Monitors updates in SOLAS and MARPOL, ensuring no new amendment is missed.
4. **The Orchestrator:** Synthesizes findings, handles conflicts between agent recommendations (e.g., structural weight vs. machinery requirements), and generates the final Certificate of Fitness.

## Key Features
- **Dynamic Routing:** Requests are automatically routed to the relevant expert agent.
- **Human-in-the-loop (HITL):** Seamless hand-off to human engineers for final verification of critical safety decisions.
- **Full Traceability:** Every decision made by an agent is logged with a reference to the specific ABS Rule or Regulation.

## Tech Stack
- **Framework:** LangGraph / Semantic Kernel
- **LLM:** GPT-4o
- **State Management:** Redis for persisting agent conversations and vessel state.

---
*Reimagining the workflow of the world's leading classification society through Agentic AI.*
