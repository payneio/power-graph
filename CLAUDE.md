# power-graph

Intelligence graph service for tracking powerful people, organizations, deals, and their connections. Uses Neo4j as the graph database.

## Commands

```bash
uv sync                          # Install deps
uv run power-graph               # Run service (port 9003)
uv run pytest tests/ -v          # Run tests
uv run ruff check .              # Lint
uv run ruff format .             # Format
```

## Architecture

- `config.py` — pydantic-settings (env prefix: `POWER_GRAPH_`)
- `models/` — Pydantic request/response models (entities, assertions, provenance)
- `routes/` — FastAPI routers (HTTP layer only, no Cypher)
- `graph/` — Neo4j Cypher queries and driver lifecycle
- Neo4j async driver initialized in FastAPI lifespan

## Key design rules

- Every assertion (deal, donation, role) requires a `source_id` for provenance
- Routes never touch Cypher directly — all DB interaction in `graph/` module
- Domain exceptions in `graph/` map to HTTP status codes in `routes/`
