"""Graph traversal queries: ego network, shortest paths."""

from .driver import get_driver


async def get_connections(canonical_id: str) -> list[dict]:
    """Get all direct connections for an entity."""
    driver = get_driver()

    async with driver.session() as session:
        result = await session.run(
            """
            MATCH (e {canonical_id: $id})-[r]-(other)
            RETURN type(r) AS rel_type,
                   properties(r) AS rel_props,
                   labels(other)[0] AS other_label,
                   other.canonical_id AS other_id,
                   other.name AS other_name,
                   other.id AS other_node_id
            """,
            id=canonical_id,
        )
        records = [record async for record in result]
        return [
            {
                "relationship": r["rel_type"],
                "properties": dict(r["rel_props"]) if r["rel_props"] else {},
                "entity_type": r["other_label"],
                "entity_id": r["other_id"] or r["other_node_id"],
                "entity_name": r["other_name"],
            }
            for r in records
        ]


async def get_ego_network(canonical_id: str, depth: int = 2) -> dict:
    """Get ego network up to N hops deep."""
    driver = get_driver()
    depth = min(depth, 4)  # Cap at 4 to prevent huge queries

    async with driver.session() as session:
        result = await session.run(
            f"""
            MATCH path = (e {{canonical_id: $id}})-[*1..{depth}]-(other)
            WHERE other.canonical_id IS NOT NULL OR other.id IS NOT NULL
            WITH DISTINCT other, min(length(path)) AS distance
            RETURN labels(other)[0] AS label,
                   coalesce(other.canonical_id, other.id) AS id,
                   other.name AS name,
                   distance
            ORDER BY distance, name
            """,
            id=canonical_id,
        )
        records = [record async for record in result]
        nodes = [
            {
                "type": r["label"],
                "id": r["id"],
                "name": r["name"],
                "distance": r["distance"],
            }
            for r in records
        ]
        return {"center_id": canonical_id, "depth": depth, "nodes": nodes}


async def find_paths(from_id: str, to_id: str, max_depth: int = 6) -> list[list[dict]]:
    """Find shortest paths between two entities."""
    driver = get_driver()
    max_depth = min(max_depth, 8)

    async with driver.session() as session:
        result = await session.run(
            f"""
            MATCH (a {{canonical_id: $from_id}}), (b {{canonical_id: $to_id}})
            MATCH path = shortestPath((a)-[*..{max_depth}]-(b))
            RETURN [n IN nodes(path) |
                {{type: labels(n)[0],
                 id: coalesce(n.canonical_id, n.id),
                 name: n.name}}
            ] AS nodes,
            [r IN relationships(path) |
                {{type: type(r), properties: properties(r)}}
            ] AS rels
            LIMIT 5
            """,
            from_id=from_id,
            to_id=to_id,
        )
        records = [record async for record in result]
        return [
            {"nodes": list(r["nodes"]), "relationships": list(r["rels"])}
            for r in records
        ]
