# power-graph

Intelligence graph for tracking powerful people and their connections.

A FastAPI service that stores and serves a graph of people, organizations, and
the relationships between them. Part of the [castle](https://github.com/payneio)
platform; its frontend is [power-graph-app](../power-graph-app).

## Running

```bash
uv sync          # Install dependencies
uv run power-graph
```

The service reads its configuration (data directory, port, etc.) from
environment variables. When run under castle, these are provided automatically.

## Development

```bash
uv run pytest tests/ -v   # Run tests
uv run ruff check .       # Lint
```

## License

Copyright (C) 2026 Paul Payne. Licensed under the GNU AGPLv3 — see [LICENSE](LICENSE).
