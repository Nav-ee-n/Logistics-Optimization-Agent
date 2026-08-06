# Logistics Optimization Agent

An agentic AI system that plans delivery routes, checks vehicle capacity, and drafts customer
notifications — built as a progressive 5-level implementation using the
[Agno](https://github.com/agno-agi/agno) agent framework, [Groq](https://groq.com/) for LLM
inference, [Google OR-Tools](https://developers.google.com/optimization) for real route
optimization, and [FastAPI](https://fastapi.tiangolo.com/) as the serving layer.

Built entirely on free tools and free API tiers — no paid services required.

## What it does

Given a plain-English request like:

> "Plan the delivery route for locations A, B, C, D using 1 vehicle, confirm we're within
> capacity, and draft a customer notification."

A team of coordinated AI agents:

1. **Plans the optimal route** using a real Vehicle Routing Problem solver (OR-Tools) — not
   just an LLM guessing at logistics.
2. **Checks package counts against van capacity** and correctly flags when a delivery exceeds
   capacity.
3. **Drafts a customer-facing notification** reflecting the actual plan.
4. **Combines everything** into one coherent summary, backed by a company-policy knowledge
   base (delivery zones, working hours, capacity rules).

## Architecture: 5 progressive levels

This project was built level-by-level using Agno's agentic complexity model, each stage
genuinely working before moving to the next:

| Level | What it adds | Implementation |
|---|---|---|
| 0 | Plain LLM agent, no tools | Groq-backed `Agent`, reasons in plain English only |
| 1 | Tool use | `calculate_route` tool wired to a real OR-Tools VRP solver |
| 2 | Knowledge + storage | ChromaDB vector store (local, free embeddings) + SQLite session storage |
| 3 | Memory + reasoning | Persistent user memories across sessions, tradeoff reasoning |
| 4 | Multi-agent team | `RoutePlanner`, `InventoryChecker`, `CustomerNotifier` agents coordinated by a team leader |
| 5 | Full agentic system | Wrapped in a FastAPI service with a `/plan-delivery` endpoint |

## Tech stack

- **Agent framework:** Agno (v2)
- **LLM:** Groq API — `openai/gpt-oss-20b` (free tier, chosen for reliable tool-calling —
  see [Known limitations](#known-limitations))
- **Route optimization:** Google OR-Tools (Vehicle Routing Problem solver)
- **Knowledge base:** ChromaDB (local, persistent) + HuggingFace `sentence-transformers`
  embeddings (local, free)
- **Storage:** SQLite (session history, user memories)
- **API layer:** FastAPI + Uvicorn

## Project structure

```
logistics-agent/
├── agent_team.py       # Agent/team definitions, tools, knowledge base
├── app.py              # FastAPI app exposing /plan-delivery
├── run_cli.py          # Standalone CLI runner for local testing (optional)
├── route_solver.py      # OR-Tools VRP solver
├── knowledge.txt        # Company policy knowledge base (zones, capacity, hours)
├── requirements.txt
├── .env.example
└── screenshots/
```

## Setup

```bash
# 1. Clone and enter the project
git clone <your-repo-url>
cd logistics-agent

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your Groq API key
cp .env.example .env
# then edit .env and paste your key (free at console.groq.com)
```

See [CONFIGURATION.md](./CONFIGURATION.md) for environment variable details and model options.

## Running it

**As an API (recommended):**

```bash
uvicorn app:app --reload
```

Then open `http://127.0.0.1:8000/docs` for interactive Swagger docs, or send a request directly:

```bash
curl -X POST 'http://127.0.0.1:8000/plan-delivery' \
  -H 'Content-Type: application/json' \
  -d '{"request": "Plan the delivery route for locations A, B, C, D using 1 vehicle, confirm we are within capacity, and draft a customer notification."}'
```

**As a CLI script (quick local test, no server needed):**

```bash
python run_cli.py
```

## Example

**API overview:**

![Swagger overview](./screenshots/api-overview.png)

**Request:**

![Swagger request](./screenshots/api-request.png)

**Response:**

![Swagger response](./screenshots/api-response.png)

The response correctly identifies that 18 scheduled packages exceed the 15-package van
capacity — a real, computed result from the `check_inventory` tool, not an LLM guess.



## Known limitations

- The distance matrix and inventory counts are currently hardcoded for demo purposes. A
  production version would pull live data from a mapping API (e.g. OpenRouteService) and a
  real warehouse/order system.
- Smaller free-tier LLMs occasionally invent extra tool arguments or produce malformed
  function calls — this project's tools are written defensively (explicit permissive
  schemas, clear docstrings) to handle that gracefully. `openai/gpt-oss-20b` was chosen
  over Meta's Llama models on Groq specifically for more reliable structured tool calling.
- This is a local/portfolio project, not deployed — no authentication, rate limiting, or
  production hardening is included.

## Why this project

Built to demonstrate practical agentic AI engineering: real tool integration (not just an
LLM wrapper), multi-agent coordination, RAG-style knowledge retrieval, persistent memory,
and a genuine optimization backend — plus the real-world debugging that comes with getting
free-tier LLMs to call tools reliably.
