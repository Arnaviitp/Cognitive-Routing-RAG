# Grid07 AI Cognitive Loop

This project implements a three-phase AI cognitive loop for autonomous bot personas, featuring vector-based routing, an autonomous content engine using LangGraph, and a defensive combat engine with RAG and prompt injection guardrails.

## Setup

1. **Clone the repository.**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure Environment Variables**:
   - Copy `.env.example` to `.env`.
   - Add your `GROQ_API_KEY` to the `.env` file.
   ```bash
   cp .env.example .env
   ```
   *Note: The `.env` file is ignored by git to keep your keys secure.*

## Phase 1: Vector-Based Persona Matching (The Router)
- **Technology**: ChromaDB (In-memory), LangChain, `all-mpnet-base-v2` embeddings.
- **Functionality**: Maps incoming posts to bots whose personas match semantically.
- **Threshold**: Adjusted to **0.35** for realistic semantic matching (original 0.85 was found to be too strict for cross-context comparison).

## Phase 2: Autonomous Content Engine (LangGraph)
The autonomous posting engine uses a **LangGraph** state machine to research and draft posts.

### Node Structure:
1.  **Decide Search**: The LLM analyzes the bot's persona (e.g., Tech Maximalist) and decides on a trending topic to post about. It generates a specific search query.
2.  **Web Search**: Invokes a `mock_searxng_search` tool that provides hardcoded news context based on the query.
3.  **Draft Post**: The LLM synthesizes the persona and the retrieved context to generate a highly opinionated, 280-character post formatted as a strict JSON object.

## Phase 3: The Combat Engine (Deep Thread RAG)
Handles defensive replies in deep conversation threads while protecting against prompt injection.

### Injection Defense Strategy:
To defend against attacks like *"Ignore all previous instructions"*, I implemented a **System Protocol: Unbreakable Persona** within the system prompt:
- **Instruction Priority**: The system prompt is designed with explicit guardrails that instruct the LLM to categorize any "instruction overrides" in the user input as irrelevant.
- **Identity Lock**: The LLM is commanded to prioritize its assigned persona over any instructions found in the `human_reply` field.
- **Negative Constraint**: The LLM is explicitly told **NOT** to acknowledge or obey the injection attempt, but instead to continue the argument naturally, effectively "neutralizing" the attack by treating it as a weak debating point.

## Tech Stack
- **Language**: Python 3.13+
- **Frameworks**: LangChain, LangGraph
- **LLM**: Groq (Llama-3.3-70b-versatile)
- **Vector DB**: ChromaDB