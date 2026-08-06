# Configuration

## Environment variables

Create a `.env` file in the project root (copy from `.env.example`):

```
GROQ_API_KEY=your_key_here
```

Get a free Groq API key at [console.groq.com](https://console.groq.com) — no credit card
required. The free tier is sufficient to run every level of this project.

## Model choice

This project uses `openai/gpt-oss-20b` on Groq for all agents and the team leader.

During development, `llama-3.3-70b-versatile` and `llama-3.1-8b-instant` were also tried.
Both occasionally produced malformed tool calls under Groq's strict function-calling
schema (a known, documented issue with Llama models on Groq — see
[agno-agi/agno#4090](https://github.com/agno-agi/agno/issues/4090)). `openai/gpt-oss-20b`
is OpenAI's own open-weight model and proved noticeably more reliable at following exact
tool schemas, so it's the default here.

To use a different model, change `MODEL_ID` in `agent_team.py`:

```python
MODEL_ID = "openai/gpt-oss-20b"  # change to any Groq-supported model id
```

## Data storage locations

All storage is local and file-based — nothing needs to be installed or run separately:

| What | Where | Notes |
|---|---|---|
| Knowledge base (vector store) | `./chroma_data/` | ChromaDB, created automatically on first run |
| Session history + user memories | `./logistics.db` | SQLite, created automatically on first run |
| Embedding model cache | HuggingFace cache (`~/.cache/huggingface`) | Downloaded once, reused after |

Both `chroma_data/` and `logistics.db` are safe to delete if you want to reset the
knowledge base or memory from scratch — they'll be regenerated on the next run.

## Editable "business data"

For this demo, the following are hardcoded in `agent_team.py` rather than pulled from a
real system:

```python
LOCATION_NAMES = ["Depot", "A", "B", "C", "D"]
DISTANCE_MATRIX = [...]        # distances between all locations
INVENTORY = {"A": 4, "B": 6, "C": 3, "D": 5}   # packages per stop
VAN_CAPACITY = 15
```

Edit these directly to try different scenarios (more stops, different package counts,
larger vans, etc.) — the OR-Tools solver and capacity checker will recompute correctly
against whatever values are set here.

Company policies (delivery zones, working hours, capacity rules) live in `knowledge.txt`
and are indexed into the knowledge base automatically on startup — edit that file to
change what the agents know about company policy.

## Ports

The FastAPI app runs on `http://127.0.0.1:8000` by default. To use a different port:

```bash
uvicorn app:app --reload --port 8080
```
